"""Post-hoc robustness of the noisy adaptive transcript under at most k corruptions."""

import csv, gzip
from itertools import combinations
from fractions import Fraction
from .core import State, bounds, winner
from .data import development, B, digest, table
from .policy import select


def guard(a, b, D, history, k, cap=None):
    if not 0 <= k <= len(history):
        raise ValueError("invalid error budget")
    intervals = []
    for dropped in combinations(range(len(history)), k):
        s = State.new(len(a))
        try:
            for i, (p, answer) in enumerate(history):
                if i not in dropped:
                    s = s.step(p, answer)
        except ValueError:
            continue
        intervals.append(bounds(s.contract(a), s.contract(b), D, s.neg, cap)[:2])
    if not intervals:
        raise ValueError("no compatible repair")
    return min(r[0] for r in intervals), max(r[1] for r in intervals)


if __name__ == "__main__":
    checks = {}
    with gzip.open(B / "runs.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if (
                r["regime"] == "noise"
                and r["policy"] == "adaptive"
                and r["budget"] == "10"
                and r["source"].endswith("_all")
            ):
                checks[r["case"], r["model"]] = r
    rows = []
    for src, group, name, model, a, b, D, z, mat, n in development():
        if not src.endswith("_all"):
            continue
        r = checks.pop((name, model))
        s = State.new(len(a))
        history = []
        errors = 0
        cap = 5 if len(a) <= 5 else 4
        l, h = Fraction(-1), Fraction(1)
        for i in range(int(r["queries"]) + 1):
            x, y = s.contract(a), s.contract(b)
            it = bounds(x, y, D, s.neg, cap)
            l, h = max(l, it[0]), min(h, it[1])
            if i == int(r["queries"]):
                break
            pair = select(s, x, y, it, "adaptive", None)
            hit = z[pair[0]] == z[pair[1]]
            if (
                int(digest("40427|" + name + "|" + model + str(pair))[:12], 16) / 2**48
                < 0.10
            ):
                hit = not hit
                errors += 1
            ans = "SAME" if hit else "DIFFERENT"
            history.append((pair, ans))
            s = s.step(pair, ans)
        assert winner(l, h) == int(r["decision"])
        ll, hh = guard(a, b, D, history, min(1, len(history)), cap)
        pred = winner(ll, hh)
        sign = int(r["sign"])
        if errors <= 1:
            assert pred in (0, sign)
        rows.append(
            dict(
                case=name,
                model=model,
                cost=len(history),
                flips=errors,
                original=winner(l, h),
                guarded=pred,
                truth=sign,
                correct=int(pred != 0 and pred == sign),
                false=int(pred != 0 and pred != sign),
            )
        )
    assert not checks
    table("guard.csv", rows)
