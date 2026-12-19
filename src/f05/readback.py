"""Independent verification of the published schedules, partitions and tables.

Uses only the standard library. No imports from the optimizer or analysis.
"""

import csv
import gzip
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def table(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def greedy(contexts):
    # Maintain gains with a line-to-test index, independent of the bit-mask implementation.
    owners = defaultdict(list)
    for i, ctx in enumerate(contexts):
        for line in ctx:
            owners[line].append(i)
    remaining = set(range(len(contexts)))
    original = list(map(len, contexts))
    gains = original.copy()
    seen = set()
    while remaining:
        if not any(gains[i] for i in remaining):
            gains = original.copy()
            seen.clear()
        chosen = min(remaining, key=lambda i: (-gains[i], i))
        remaining.remove(chosen)
        yield chosen
        for line in contexts[chosen]:
            if line not in seen:
                seen.add(line)
                for j in owners[line]:
                    gains[j] -= 1


def direction(d):
    return (d > 0) - (d < 0)


def inspect(r, trace, cases, order):
    key = trace["case"], trace["timing"]
    timing = key[1]
    runs = r["runs"]

    def durations(name):
        u, v = runs[name]
        return (
            [x + y for x, y in zip(u["ns"], v["ns"])]
            if not timing
            else runs[name][timing - 1]["ns"]
        )

    fixed = durations("fixed")
    duration = durations("AB")
    short = sorted(range(len(fixed)), key=lambda i: (fixed[i], i))
    check(trace["coverage_order"] == order and trace["qtf_order"] == short, "schedules")
    fails = runs["AB"][0]["fail"]
    ids = [r["ids"][i] for i in fails]
    check(
        trace["failures_in_suite"] == fails and trace["failure_ids"] == ids,
        "original identities",
    )
    check(len(ids) == len(set(ids)), "ID collision")
    labels = [int(i in runs["B"][0]["fail"]) for i in fails]
    check(trace["labels"] == labels, "repair attribution")

    def midpoints(schedule):
        total = 0
        coords = {}
        for i in schedule:
            coords[i] = total + duration[i]
            total += 2 * duration[i]
        return [coords[i] for i in fails]

    a, b = midpoints(order), midpoints(short)
    D = 2 * sum(duration)
    check(trace["coordinates"] == [a, b] and D == trace["D"], "midpoints")

    def areas(part):
        return [
            1 - F(sum(min(t[i] for i in block) for block in part), D * len(part))
            for t in (a, b)
        ]

    x, y = areas([[i for i, v in enumerate(labels) if v == z] for z in (0, 1)])
    one = direction(min(b) - min(a))
    many = direction(sum(b) - sum(a))
    check(len(trace["steps"]) == 4, "budgets")
    prior = []
    stopped = False
    for budget, step in enumerate(trace["steps"]):
        row = cases.pop((*key, budget))
        check(
            (row["panel"], row["project"]) == (r["provenance"], r["project"]), "panel"
        )
        check(
            [F(row[k]) for k in ("A_score", "B_score", "truth")] == [x, y, x - y],
            "reference",
        )
        check(
            [int(row[k]) for k in ("one", "singletons", "guess")]
            == [one, many, one if one == many else 0],
            "two extremes",
        )
        answers = step["answers"]
        check(step["budget"] == budget and answers[: len(prior)] == prior, "prefix")
        check(
            len(answers) == int(row["requests"]) == (len(prior) if stopped else budget),
            "query count",
        )
        for (i, j), answer in answers:
            check(
                answer == ("SAME" if labels[i] == labels[j] else "DIFFERENT"),
                "simulated answer",
            )
        lo, hi = F(row["lo"]), F(row["hi"])
        check(lo <= x - y <= hi and F(row["width"]) == hi - lo, "containment")
        win = int(lo > 0) - int(hi < 0)
        status = "strict" if win else "tie" if lo == hi == 0 else "unresolved"
        check(status == row["outcome"] and int(row["win"]) == win, "certificate")
        prior = answers
        stopped = status != "unresolved"
        check(len(step["witnesses"]) == 2, "witness count")
        for part, target, name in zip(step["witnesses"], (lo, hi), ("lo", "hi")):
            check(
                sorted(v for g in part for v in g) == list(range(len(ids)))
                and all(part),
                "original partition",
            )
            owner = {ids[i]: j for j, g in enumerate(part) for i in g}
            for (i, j), answer in answers:
                check(
                    (owner[ids[i]] == owner[ids[j]]) == (answer == "SAME"),
                    "original evidence",
                )
            u, v = areas(part)
            check(u - v == target == F(step[name]), "attainment")


def aggregates(out, rows, projects):
    for filename, depths in (("agreement", 1), ("budgets", 4)):
        keys = {
            (p, t, b, s)
            for p in projects + ["ALL"]
            for t in range(3)
            for b in range(depths)
            for s in ("historical", "reconstructed")
        }
        for entry in table(out / (filename + ".csv")):
            project, t, b, panel = (
                entry["project"],
                int(entry["timing"]),
                int(entry.get("budget", 0)),
                entry["panel"],
            )
            keys.remove((project, t, b, panel))
            selected = [
                r
                for r in rows
                if (project in ("ALL", r["project"]))
                and (int(r["timing"]), int(r["budget"]), r["panel"]) == (t, b, panel)
            ]
            check(len(selected) == int(entry["cases"]), "denominator")
            if depths == 1:
                agree = [r for r in selected if int(r["guess"])]
                withheld = [r for r in agree if F(r["lo"]) <= 0 <= F(r["hi"])]
                wrong = [r for r in withheld if F(r["truth"]) * int(r["guess"]) <= 0]
                check(
                    [
                        int(entry[k])
                        for k in (
                            "agree",
                            "withheld",
                            "wrong_guess",
                            "correct_guess",
                            "wrong_against_tie",
                        )
                    ]
                    == [
                        len(agree),
                        len(withheld),
                        len(wrong),
                        len(withheld) - len(wrong),
                        sum(F(r["truth"]) == 0 for r in wrong),
                    ],
                    "withholding",
                )
            else:
                counts = Counter(r["outcome"] for r in selected)
                check(
                    all(
                        int(entry[k]) == counts[k]
                        for k in ("strict", "tie", "unresolved", "incorrect")
                    ),
                    "decisions",
                )
                check(
                    int(entry["requests"]) == sum(int(r["requests"]) for r in selected),
                    "leverage counts",
                )
        check(not keys, "missing table entries")


def verify(root, out):
    with gzip.open(root / "runs.json.gz") as stream:
        inputs = json.load(stream)
    records = {r["case"]: r for r in inputs if r["status"] == "eligible"}
    rows = table(out / "cases.csv")
    cases = {(r["case"], int(r["timing"]), int(r["budget"])): r for r in rows}
    pending = {(k, t) for k in records for t in range(3)}
    check(len(rows) == len(cases) == 4 * len(pending), "case count")
    orders = {k: list(greedy(r["coverage"])) for k, r in records.items()}
    with (out / "witnesses.jsonl").open() as stream:
        for line in stream:
            tr = json.loads(line)
            k = tr["case"]
            pending.remove((k, tr["timing"]))
            inspect(records[k], tr, cases, orders[k])
    check(not pending and not cases, "missing evidence")
    projects = [
        v.split("/")[1] for v in json.loads((root / "projects.json").read_text())
    ]
    aggregates(out, rows, projects)
    print(
        f"Verified {len(records)} comparisons, {len(rows)} states, {2*len(rows)} expanded witnesses and both tables."
    )


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
