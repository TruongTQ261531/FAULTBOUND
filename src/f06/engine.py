"""Offline paired verification, with a full-order scoring path independent of the solvers."""

import csv
import gzip
import json
from fractions import Fraction as F
from functools import partial
from pathlib import Path

from f04b import core
from f04d import solver
from f05.adapter import project, leverage, validate, score, require

ROOT = Path("results")
TIMINGS = ("Median", "Run 1", "Run 2")
CLASSES = ("agreement", "both_tie", "one_tie", "opposing_signs")
STATES = (
    "certified_win",
    "proved_tie",
    "withheld_correct",
    "wrong_agreement",
    *CLASSES[1:],
)
GROUP = ("panel", "config", "schedule_a", "schedule_b", "metric", "timing")
DECISIONS = ("A", "B", "proved_tie", "unresolved")


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def lines(path, records):
    with path.open("w") as f:
        for row in records:
            print(json.dumps(row, separators=(",", ":")), file=f)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def eligible(phase):
    with gzip.open(ROOT / phase / "runs.json.gz") as f:
        return [r for r in json.load(f) if r["status"] == "eligible"]


def costs(r, mode, t):
    x, y = r["runs"][mode]
    return (
        [a + b for a, b in zip(x["ns"], y["ns"])]
        if t == 0
        else r["runs"][mode][t - 1]["ns"]
    )


def sign(v):
    return int(v > 0) - int(v < 0)


def extreme(a, b):
    if a == b:
        return "agreement" if a else "both_tie"
    return "one_tie" if not a * b else "opposing_signs"


def decision(lo, hi):
    if lo > 0:
        return "A"
    if hi < 0:
        return "B"
    return "proved_tie" if lo == hi == 0 else "unresolved"


def direct(order, cost, failed, part):
    """Area under detection fraction. Passes consume cost even before the first detection."""
    by_id = {failed[v]: j for j, g in enumerate(part) for v in g}
    found = set()
    area = 0
    for i in order:
        before = len(found)
        if i in by_id:
            found.add(by_id[i])
        area += (before + len(found)) * cost[i]
    require(len(found) == len(part), "missed block")
    return F(area, 2 * sum(cost) * len(found))


def suite(orders, metric, ab, failed):
    n = len(ab)
    expected = list(range(n))
    require(
        len(orders) == 2 and all(sorted(v) == expected for v in orders), "full orders"
    )
    require(all(type(c) is int and c >= 0 for c in ab) and sum(ab) > 0, "cost vector")
    require(metric in ("APFD", "APFDc"), "metric")
    if metric == "APFD":

        def coords(order):
            rank = {v: i for i, v in enumerate(order, 1)}
            return tuple(rank[i] for i in failed)

        a, b = map(coords, orders)
        D = n
        cost = [1] * n
    else:
        cost = ab
        a, D = core.midpoint(orders[0], dict(enumerate(ab)), failed)
        b, d = core.midpoint(orders[1], dict(enumerate(ab)), failed)
        require(D == d, "normalization")

    def integrate(part):
        return tuple(direct(order, cost, failed, part) for order in orders)

    return a, b, D, integrate


def solve(a, b, D, answers, integrate=None):
    s, x, y = project(a, b, answers)
    d = solver.interval(x, y, D, s.neg, solve=partial(solver.kernel, mode="frontier"))
    other = core.bounds(x, y, D, s.neg, cap=None)
    require(d[4] and other[4] and d[:2] == other[:2] and d[0] <= d[1], "D/B interval")
    witnesses = {}
    for engine, solution in [("D", d), ("B", other)]:
        endpoints = []
        for val, blocks in zip(solution[:2], solution[2:4]):
            require(isinstance(val, F), "non-rational endpoint")
            require(
                sorted(v for g in blocks for v in g) == list(range(len(s.groups))),
                "component partition",
            )
            part = tuple(
                tuple(i for vertex in g for i in s.groups[vertex]) for g in blocks
            )
            validate(part, a, b, D, answers, val)
            if integrate:
                first, second = integrate(part)
                require(first - second == val, "direct witness area")
            endpoints.append(part)
        witnesses[engine] = endpoints
    return s, x, y, d, witnesses


def evaluate(key, a, b, D, z, integrate=None):
    """Original failure indices persist across all contracted states."""
    m = len(z)
    require(m == len(a) == len(b) > 0 and D > 0, "unaligned data")
    ref = [[i for i, c in enumerate(z) if c == j] for j in sorted(set(z))]
    truth = score(a, b, D, ref)
    if integrate:
        first, second = integrate(ref)
        require(first - second == truth, "reference area")
    one, many = sign(min(b) - min(a)), sign(sum(b) - sum(a))
    kind = extreme(one, many)
    agree = kind == "agreement"
    wrong = agree and one != sign(truth)
    out = []
    steps = []
    log = []
    previous = None
    for budget in range(4):
        state, x, y, res, parts = solve(a, b, D, log, integrate)
        lo, hi = res[:2]
        require(lo <= truth <= hi, "reference escaped")
        if previous:
            require(previous[0] <= lo <= hi <= previous[1], "widening")
        else:
            require(
                lo <= F(min(b) - min(a), D) <= hi
                and lo <= F(sum(b) - sum(a), m * D) <= hi,
                "extreme containment",
            )
        dec = decision(lo, hi)
        require(
            dec == "unresolved"
            or dec == {-1: "B", 0: "proved_tie", 1: "A"}[sign(truth)],
            "incorrect certificate",
        )
        if dec != "unresolved":
            category = "proved_tie" if dec == "proved_tie" else "certified_win"
        elif agree:
            category = "wrong_agreement" if wrong else "withheld_correct"
        else:
            category = kind
        challenge = (lo if one == 1 else -hi) if agree else None
        out.append(
            dict(
                **key,
                budget=budget,
                m=m,
                sign_one=one,
                sign_singletons=many,
                extremes=kind,
                reference_sign=sign(truth),
                truth=str(truth),
                lo=str(lo),
                hi=str(hi),
                verifier_decision=dec,
                classification=category,
                wrong_guess=int(wrong),
                reversal=int(agree and one * truth < 0),
                wrong_vs_tie=int(wrong and not truth),
                contrary=int(agree and challenge < 0),
                zero_only=int(agree and challenge == 0),
                requests=len(log),
                transcript=json.dumps(log, separators=(",", ":"))
            )
        )
        steps.append(
            dict(
                budget=budget,
                answers=list(log),
                groups=state.groups,
                edges=sorted(state.neg),
                lo=str(lo),
                hi=str(hi),
                witnesses=parts,
            )
        )
        previous = lo, hi
        if budget < 3 and dec == "unresolved":
            pair = leverage(state, x, y, res)
            require(
                pair is not None and pair not in [p for p, _ in log], "invalid query"
            )
            i, j = pair
            log.append((pair, "SAME" if z[i] == z[j] else "DIFFERENT"))
    trace = dict(**key, a=a, b=b, D=D, labels=z, steps=steps)
    if integrate:
        trace.update(A_score=str(first), B_score=str(second))
    return out, trace


def from_orders(r, orders, t, panel, config, names, metric):
    failures = r["runs"]["AB"][0]["fail"]
    left, right = [set(r["runs"][k][0]["fail"]) for k in ("A", "B")]
    require(
        left and right and not left & right and sorted(left | right) == failures,
        "failure mapping",
    )
    z = [int(i in right) for i in failures]
    require(len(r["ids"]) == len(set(r["ids"])) == len(orders[0]), "ID alignment")
    key = dict(
        panel=panel,
        config=config,
        schedule_a=names[0],
        schedule_b=names[1],
        metric=metric,
        timing=TIMINGS[t],
        project=r["project"],
        case=r["case"],
    )
    a, b, D, integrate = suite(orders, metric, costs(r, "AB", t), failures)
    rows, tr = evaluate(key, a, b, D, z, integrate)
    tr.update(orders=orders, failures=failures, ids=[r["ids"][i] for i in failures])
    return rows, tr
