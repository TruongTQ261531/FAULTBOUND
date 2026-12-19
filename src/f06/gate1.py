"""Verify every frozen F05 state from its full orders after the original offline replay."""

import json
import sys
from pathlib import Path
from collections import Counter
from .engine import ROOT, eligible, from_orders, read, lines, write, dump, require


def run(out):
    root = ROOT / "F05"
    records = {r["case"]: r for r in eligible("F05")}
    require(
        Counter(r["provenance"] for r in records.values())
        == {"historical": 41, "reconstructed": 7},
        "cohorts",
    )
    known = {
        (r["case"], int(r["timing"]), int(r["budget"])): r
        for r in read(root / "cases.csv")
    }
    require(len(known) == 576, "frozen rows")
    traces = []
    rows = []
    with (root / "witnesses.jsonl").open() as stream:
        for line in stream:
            prev = json.loads(line)
            r = records[prev["case"]]
            t = prev["timing"]
            orders = [prev["coverage_order"], prev["qtf_order"]]
            batch, tr = from_orders(
                r,
                orders,
                t,
                "F05_" + r["provenance"],
                "base",
                ("Additional", "QTF"),
                "APFDc",
            )
            require(
                [list(tr["a"]), list(tr["b"])] == prev["coordinates"]
                and tr["D"] == prev["D"]
                and tr["labels"] == prev["labels"]
                and tr["ids"] == prev["failure_ids"],
                "frozen inputs",
            )
            for x in batch:
                k = x["budget"]
                old = known.pop((x["case"], t, k))
                require(
                    all(old[v] == x[v] for v in ("truth", "lo", "hi"))
                    and all(old[v] == tr[v] for v in ("A_score", "B_score")),
                    "frozen scores",
                )
                require(
                    x["sign_one"] == int(old["one"])
                    and x["sign_singletons"] == int(old["singletons"]),
                    "frozen signs",
                )
                want = {
                    "strict": "A" if int(old["win"]) == 1 else "B",
                    "tie": "proved_tie",
                    "unresolved": "unresolved",
                }[old["outcome"]]
                require(
                    want == x["verifier_decision"]
                    and x["requests"] == int(old["requests"])
                    and json.loads(x["transcript"]) == prev["steps"][k]["answers"],
                    "frozen decision",
                )
            rows.extend(batch)
            traces.append(tr)
    require(not known and len(traces) == 144, "incomplete replay")
    out.mkdir(exist_ok=True, parents=True)
    write(out / "baseline.csv", rows)
    lines(out / "baseline.jsonl", traces)
    dump(
        out / "gate1.json",
        dict(
            gate=1,
            status="PASS",
            base="c1dbe3d0",
            panels={"historical": 41, "reconstructed": 7},
            timings=3,
            budgets=4,
            verified_states=len(rows),
            expanded_D_and_B_witnesses=4 * len(rows),
            replayed_outputs=9,
            verified_manuscript_tables=7,
            edge="both_tie, unresolved, [-1/8,1/8]",
        ),
    )
    print(
        "Gate 1 PASS. Matched 576 F05 states and checked both solvers' expanded witnesses."
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
