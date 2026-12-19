"""Four locked within-case sensitivity contrasts, with independently checked schedules."""

from collections import Counter, defaultdict
import json
import sys
from pathlib import Path
from .engine import (
    ROOT,
    GROUP,
    TIMINGS,
    STATES,
    CLASSES,
    DECISIONS,
    costs,
    eligible,
    from_orders,
    lines,
    write,
    read,
    require,
    dump,
)
from .schedules import ca_add, verify_ca

CONFIGS = {
    "M": ("Additional", "QTF", "APFD"),
    "S": ("CA-Add", "QTF", "APFDc"),
    "T": ("Additional", "Total", "APFD"),
    "O": ("QTF", "Observed", "APFDc"),
}


def cross(records, out):
    old = [
        r
        for r in eligible("F04_D")
        if not r["secondary"] and r["project"] not in ("pyflakes", "pycodestyle")
    ]
    checks = []
    for cell, data, sizes, reason in (
        (
            "X1",
            records,
            (41, 7),
            "F05 stores unprefixed SHA-256 IDs only. Missing raw node IDs and the original F04D-prefixed hash permutation.",
        ),
        (
            "X2",
            old,
            (22, 6),
            "F04-D has no matching fixed per-test production-line trace or line dictionary.",
        ),
    ):
        for stratum, n in zip(("historical", "reconstructed"), sizes):
            subset = [r for r in data if r["provenance"] == stratum]
            require(len(subset) == n, "cross-cell denominator")
            if cell == "X1":
                missing = sum(
                    not any(k in r for k in ("raw_ids", "raw_node_ids", "hash_order"))
                    and all(len(v) == 64 and int(v, 16) >= 0 for v in r["ids"])
                    for r in subset
                )
            else:
                missing = sum(
                    not {"coverage", "lines", "trace_order"}.issubset(r) for r in subset
                )
            require(missing == n, "unexpected input inventory")
            checks.append(
                dict(
                    cell=cell,
                    source="F05" if cell == "X1" else "F04_D",
                    panel=stratum,
                    cases=n,
                    missing=missing,
                    evaluated=0,
                    status="BLOCKED_INPUT",
                    reason=reason,
                )
            )
    write(out / "cross_cells.csv", checks)


def new_rows(r, t, orig):
    cov = r["coverage"]
    fixed = costs(r, "fixed", t)
    add, qtf = orig["orders"]
    require(qtf == sorted(range(len(cov)), key=lambda i: (fixed[i], i)), "QTF")
    ca = ca_add(cov, fixed)
    verify_ca(cov, fixed, ca)
    total = sorted(range(len(cov)), key=lambda i: (-len(cov[i]), i))
    require(
        all((len(cov[i]), -i) > (len(cov[j]), -j) for i, j in zip(total, total[1:])),
        "Total",
    )
    orders = {
        "Additional": add,
        "QTF": qtf,
        "CA-Add": ca,
        "Total": total,
        "Observed": r["runs"]["fixed"][0]["order"],
    }
    for code, (first, second, metric) in CONFIGS.items():
        yield from_orders(
            r,
            [orders[first], orders[second]],
            t,
            orig["panel"],
            code,
            (first, second),
            metric,
        )


def groups(rows, fields):
    partition = defaultdict(list)
    for r in rows:
        partition[tuple(r[k] for k in fields)].append(r)
    for key in sorted(partition):
        yield dict(zip(fields, key)), partition[key]


def summarize(rows, fields):
    for key, cell in groups(rows, fields):
        n = len(cell)
        require(n == len({r["case"] for r in cell}), "duplicate observation")
        counts = Counter(r["classification"] for r in cell)
        extremes = Counter(r["extremes"] for r in cell)
        d = Counter(r["verifier_decision"] for r in cell)
        require(
            sum(counts[k] for k in STATES)
            == sum(extremes[k] for k in CLASSES)
            == sum(d[k] for k in DECISIONS)
            == n,
            "state totals",
        )
        record = dict(
            **key,
            cases=n,
            agree=extremes["agreement"],
            **{"extreme_" + k: extremes[k] for k in CLASSES[1:]},
            wins_A=d["A"],
            wins_B=d["B"],
            unresolved=d["unresolved"],
            false_certificates=0,
            **{k: counts[k] for k in STATES}
        )
        for name in (
            "contrary",
            "zero_only",
            "wrong_guess",
            "reversal",
            "wrong_vs_tie",
            "requests",
        ):
            record[name] = sum(int(r[name]) for r in cell)
        if key["budget"] == "0":
            require(
                record["agree"]
                == record["certified_win"] + record["contrary"] + record["zero_only"]
                and record["wrong_agreement"] == record["wrong_guess"]
                and record["wrong_guess"]
                == record["reversal"] + record["wrong_vs_tie"],
                "b0 accounting",
            )
        yield record


def transitions(base, new, out):
    fields = (
        "classification",
        "sign_one",
        "sign_singletons",
        "extremes",
        "reference_sign",
        "verifier_decision",
        "truth",
        "lo",
        "hi",
    )
    lookup = {
        (r["panel"], r["timing"], r["case"]): r for r in base if r["budget"] == "0"
    }
    table = []
    for r in new:
        if r["budget"] != "0":
            continue
        ref = lookup[r["panel"], r["timing"], r["case"]]
        key = {k: r[k] for k in GROUP + ("project", "case")}
        require(r["project"] == ref["project"], "project pairing")
        table.append(
            dict(
                **key,
                **{"base_" + k: ref[k] for k in fields},
                **{k: r[k] for k in fields}
            )
        )
    require(len(table) == len(lookup) * len(CONFIGS), "pair count")
    write(out / "transitions.csv", table)
    matrix = []
    for key, cell in groups(table, GROUP):
        counts = Counter((r["base_classification"], r["classification"]) for r in cell)
        for i in STATES:
            for j in STATES:
                matrix.append(
                    dict(**key, before=i, after=j, count=counts[i, j], cases=len(cell))
                )
    write(out / "transition_counts.csv", matrix)


def old_example():
    old = next(
        r for r in eligible("F04_D") if r["case"] == "jinja.0" and not r["secondary"]
    )
    order = sorted(range(len(old["ids"])), key=costs(old, "fixed", 0).__getitem__)
    rows, trace = from_orders(
        old,
        [order, old["hash_order"]],
        0,
        "F04D_historical",
        "legacy",
        ("Duration", "F04D hash"),
        "APFDc",
    )
    archive = next(
        r
        for r in read(ROOT / "F04_E/histories.csv")
        if r["case"] == "jinja.0" and r["timing"] == r["budget"] == "0"
    )
    require(
        all(str(rows[0][k]) == archive[k] for k in ("lo", "hi", "truth"))
        and rows[0]["contrary"]
        and str(rows[0]["sign_one"]) == archive["one"]
        and str(rows[0]["sign_singletons"]) == archive["singletons"],
        "F04-E example",
    )
    return rows[0], trace


def example(r, tr):
    step = tr["steps"][0]
    return dict(
        result=r,
        source=(
            "results/F04_E/histories.csv and results/F04_D/runs.json.gz"
            if r["config"] == "legacy"
            else "results/F06/traces.jsonl"
        ),
        counts_in_F06=r["config"] != "legacy",
        a=tr["a"],
        b=tr["b"],
        D=tr["D"],
        failure_ids=tr["ids"],
        labels=tr["labels"],
        lower_partition=step["witnesses"]["D"][0],
        upper_partition=step["witnesses"]["D"][1],
    )


def run(out):
    require(json.loads((out / "gate1.json").read_text())["status"] == "PASS", "Gate 1")
    records = eligible("F05")
    cross(records, out)
    with (out / "baseline.jsonl").open() as f:
        baseline = {(r["case"], r["timing"]): r for r in map(json.loads, f)}
    rows = []
    traces = []
    candidates = []
    winners = []
    for record in records:
        for t, label in enumerate(TIMINGS):
            orig = baseline.pop((record["case"], label))
            for batch, tr in new_rows(record, t, orig):
                rows.extend(batch)
                traces.append(tr)
                first = batch[0]
                # Prefer a short historical median example, then primary and fewer failures.
                key = (
                    first["panel"] != "F05_historical",
                    t,
                    first["config"] not in ("M", "S"),
                    first["m"],
                    first["case"],
                    first["config"],
                )
                if first["contrary"]:
                    candidates.append((key, first, tr))
                if first["classification"] == "certified_win":
                    winners.append((key, first, tr))
    require(not baseline and len(traces) == 576 and len(rows) == 2304, "new states")
    write(out / "cases.csv", rows)
    lines(out / "traces.jsonl", traces)
    base = read(out / "baseline.csv")
    new = read(out / "cases.csv")
    transitions(base, new, out)
    summary = list(summarize(base + new, GROUP + ("budget",)))
    require(
        len(summary) == 120
        and all(
            r["cases"] == (41 if r["panel"] == "F05_historical" else 7) for r in summary
        ),
        "stratum totals",
    )
    write(out / "summary.csv", summary)
    write(
        out / "projects.csv", list(summarize(base + new, GROUP + ("project", "budget")))
    )
    challenge = min(candidates)[1:] if candidates else old_example()
    dump(
        out / "examples.json",
        dict(contrary=example(*challenge), free_win=example(*min(winners)[1:])),
    )
    dump(
        out / "gate2.json",
        dict(
            gate=2,
            status="PASS",
            X1="BLOCKED_INPUT",
            X2="BLOCKED_INPUT",
            scope="within-F05 sensitivity",
            configurations=list(CONFIGS),
            states=len(rows),
            D_and_B_witnesses=4 * len(rows),
            zero_budget_cells=24,
            contrary_example_source=challenge[0]["config"],
            new_contrary_present=bool(candidates),
        ),
    )
    print("Gate 2 PASS. X1 and X2 BLOCKED_INPUT. Verified 2,304 new states.")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
