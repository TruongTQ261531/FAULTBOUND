"""Conservative paired mean bounds on each separate locked benchmark cell."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
import json
import sys
from .engine import GROUP, read, write, dump, require
from .gate2 import groups

FIELDS = ("lo", "truth", "hi")


def direction(lo, hi):
    return "A" if lo > 0 else "B" if hi < 0 else "uncertified"


def average(values):
    require(len(values) > 0, "empty cell")
    lo, truth, hi = [sum(column, F(0)) / len(values) for column in zip(*values)]
    require(lo <= truth <= hi, "mean containment")
    return lo, truth, hi


def bounds(rows):
    """Compute macro both by grouping and by applying per-case project weights."""
    n = len(rows)
    require(n and len({r["case"] for r in rows}) == n, "case denominator")
    group = defaultdict(list)
    for r in rows:
        triple = tuple(F(r[k]) for k in FIELDS)
        require(triple[0] <= triple[1] <= triple[2], "case containment")
        group[r["project"]].append(triple)
    j = len(group)
    project = {p: average(vals) for p, vals in sorted(group.items())}
    per_case = average([x for cases in group.values() for x in cases])
    macro = average(list(project.values()))
    for k, expected in enumerate(macro):
        require(
            expected
            == sum(F(r[FIELDS[k]]) / (j * len(group[r["project"]])) for r in rows),
            "macro weighting",
        )
        require(
            per_case[k] == sum(len(group[p]) * v[k] for p, v in project.items()) / n,
            "case weighting",
        )
    return project, {"case": per_case, "macro_project": macro}


def output(key, triple):
    lo, truth, hi = triple
    return dict(
        **key,
        **{k: str(v) for k, v in zip(FIELDS, triple)},
        **{k + "_decimal": format(float(v), ".9f") for k, v in zip(FIELDS, triple)},
        direction=direction(lo, hi)
    )


def run(out):
    require(json.loads((out / "gate3.json").read_text())["status"] == "PASS", "Gate 3")
    rows = [
        r
        for file in ("baseline.csv", "cases.csv", "controls.csv")
        for r in read(out / file)
    ]
    projects = []
    averages = []
    for spec, sample in groups(rows, GROUP):
        by_budget = dict()
        for r in sample:
            by_budget.setdefault(int(r["budget"]), []).append(r)
        require(set(by_budget) == set(range(4)), "missing budget")
        reference = None
        prior = {}
        for b in range(4):
            cell = by_budget[b]
            current = {(r["case"], r["project"], r["truth"]) for r in cell}
            require(
                reference is None or reference == current,
                "changing cases or references",
            )
            reference = current
            for r in cell:
                t = json.loads(r["transcript"])
                require(int(r["requests"]) == len(t) <= b, "actual requests")
                if b:
                    prev = prior[r["case"]]
                    past = json.loads(prev["transcript"])
                    require(
                        t[: len(past)] == past
                        and len(t)
                        == len(past) + int(prev["verifier_decision"] == "unresolved"),
                        "leverage prefix",
                    )
                    require(
                        F(prev["lo"]) <= F(r["lo"]) <= F(r["hi"]) <= F(prev["hi"]),
                        "nested bounds",
                    )
                    if prev["verifier_decision"] != "unresolved":
                        require(
                            all(
                                prev[k] == r[k] for k in (*FIELDS, "verifier_decision")
                            ),
                            "carried decision",
                        )
                prior[r["case"]] = r
            by_project, means = bounds(cell)
            counts = Counter(r["project"] for r in cell)
            meta = dict(
                **spec,
                budget=b,
                policy="empty" if not b else "own leverage, truthful, stop and carry"
            )
            for p, values in by_project.items():
                projects.append(
                    output(dict(**meta, project=p, cases=counts[p]), values)
                )
            for weights, values in means.items():
                averages.append(
                    output(
                        dict(
                            **meta,
                            weights=weights,
                            cases=len(cell),
                            projects=len(counts),
                            requests=sum(int(r["requests"]) for r in cell)
                        ),
                        values,
                    )
                )
    require(len(averages) == 47 * 4 * 2, "mean rows")
    write(out / "means.csv", averages)
    write(out / "project_means.csv", projects)
    dump(
        out / "gate4.json",
        dict(
            gate=4,
            GateC="HOLD",
            mean_checks="PASS",
            cell_count=47,
            budgets=4,
            weightings=["case", "macro_project"],
            rows=len(averages),
            project_rows=len(projects),
            acceptance="Requires successful src/f06/reproduce.sh including byte comparison.",
        ),
    )
    print(
        "Gate 4 means checked. Full acceptance requires the remaining artifact checks."
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
