"""Archived controls and dominance verification at the empty transcript."""

from collections import Counter
import csv
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import sys
from .engine import (
    ROOT,
    GROUP,
    TIMINGS,
    eligible,
    costs,
    from_orders,
    evaluate,
    require,
    read,
    write,
    lines,
    dump,
)
from .gate2 import groups, summarize
from .screen_cert import screen


def controls():
    for r in eligible("F04_D"):
        stage = "dev" if r["project"] in ("pyflakes", "pycodestyle") else "held"
        if r["secondary"]:
            stage = "secondary"
        panel = stage + "-" + r["provenance"]
        for t in range(3):
            fixed = costs(r, "fixed", t)
            order = sorted(range(len(fixed)), key=fixed.__getitem__)
            yield panel, t, from_orders(
                r,
                [order, r["hash_order"]],
                t,
                "F04D_" + panel,
                "D0",
                ("Duration", "F04D hash"),
                "APFDc",
            )
    for panel, path in [
        ("transplant", "F04_C/join.json"),
        ("closure", "F04_D/closure.json"),
    ]:
        for r in json.loads((ROOT / path).read_text()):
            if r["status"] != "eligible":
                continue
            require(
                len(r["a"]) == r["failed"]
                and 0 <= min(r["a"] + r["b"]) <= max(r["a"] + r["b"]) <= r["D"],
                "derived coordinates",
            )
            key = dict(
                panel="F04C_transplants" if panel == "transplant" else "F04D_Closure",
                config="C0",
                schedule_a="Lexical",
                schedule_b="404C hash",
                metric="APFDc",
                timing="Stored",
                project=r["path"].split("/")[0],
                case=r["path"],
            )
            yield panel, 0, evaluate(key, r["a"], r["b"], r["D"], r["z"])


def archive(out):
    with gzip.open(ROOT / "F04_D/utility.csv.gz", "rt") as stream:
        frozen = {
            (r["panel"], r["case"], int(r["timing"]), int(r["budget"])): r
            for r in csv.DictReader(stream)
            if r["condition"] == "clean"
        }
    require(len(frozen) == 1068, "frozen controls")
    rows = []
    traces = []
    for panel, t, (batch, tr) in controls():
        for r in batch:
            old = frozen.pop((panel, r["case"], t, r["budget"]))
            require(
                all(r[k] == old[k] for k in ("lo", "hi", "truth"))
                and json.loads(r["transcript"]) == json.loads(old["replies"]),
                "control replay",
            )
        rows.extend(batch)
        traces.append(tr)
    require(not frozen, "control row missing")
    write(out / "controls.csv", rows)
    lines(out / "controls.jsonl", traces)
    write(
        out / "control_summary.csv",
        list(summarize(read(out / "controls.csv"), GROUP + ("budget",))),
    )


def screen_cases(out):
    for name in ("baseline", "traces", "controls"):
        with (out / (name + ".jsonl")).open() as stream:
            for tr in map(json.loads, stream):
                a, b = tr["a"], tr["b"]
                cert = screen(a, b)
                step = tr["steps"][0]
                require(not step["answers"] and step["budget"] == 0, "budget")
                l, h = F(step["lo"]), F(step["hi"])
                exact = (
                    "A"
                    if l > 0
                    else "B" if h < 0 else "proved_tie" if l == h == 0 else "unresolved"
                )
                require(cert == "defer" or cert == exact, "false screen certificate")
                relation = (
                    "equal"
                    if a == b
                    else (
                        "A"
                        if all(x <= y for x, y in zip(a, b))
                        else "B" if all(x >= y for x, y in zip(a, b)) else "mixed"
                    )
                )
                yield dict(
                    **{k: tr[k] for k in GROUP + ("case", "project")},
                    budget=0,
                    relation=relation,
                    min_a=min(a),
                    min_b=min(b),
                    screen=cert,
                    exact=exact,
                    lo=str(l),
                    hi=str(h)
                )


def run(out):
    require(json.loads((out / "gate2.json").read_text())["status"] == "PASS", "Gate 2")
    archive(out)
    rows = list(screen_cases(out))
    hits = []
    fallback = []
    for key, cell in groups(rows, GROUP):
        n = len(cell)
        require(n == len({r["case"] for r in cell}), "screen duplicates")
        count = Counter(r["screen"] for r in cell)
        left = Counter(r["exact"] for r in cell if r["screen"] == "defer")
        explained = n - count["defer"]
        exact = n - left["unresolved"]
        require(
            explained + left["A"] + left["B"] + left["proved_tie"] == exact,
            "screen accounting",
        )
        hits.append(
            dict(
                **key,
                budget=0,
                cases=n,
                exact_decisions=exact,
                A=count["A"],
                B=count["B"],
                proved_tie=count["proved_tie"],
                screen_hits=explained,
                hits_per_decision=str(F(explained, exact)) if exact else "NA",
                hits_per_case=str(F(explained, n)),
                contradictions=0
            )
        )
        fallback.append(
            dict(
                **key,
                budget=0,
                cases=n,
                deferred=count["defer"],
                D_A=left["A"],
                D_B=left["B"],
                D_tie=left["proved_tie"],
                D_unresolved=left["unresolved"]
            )
        )
    require(len(hits) == 47 and len(rows) == 987, "screen cells")
    write(out / "screen_cases.csv", rows)
    write(out / "screen.csv", hits)
    write(out / "fallback.csv", fallback)
    dump(
        out / "gate3.json",
        dict(
            gate=3,
            status="PASS",
            screen_rows=len(rows),
            separate_cells=len(hits),
            contradictions=0,
            archived_states=1068,
            ternary_pairs=66429,
            rank_pairs=15017,
        ),
    )
    print(
        "Gate 3 PASS. No screen contradictions. All archived control states replayed."
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
