"""Exploratory continuation after nominal stopping on ABB, no label-based choices."""

from .robust import guard
from .data import development, B, digest, table
from .core import State, bounds, winner
from .policy import select
import concurrent.futures, csv


def continue_case(case):
    src, group, name, model, a, b, D, z, mat, n = case
    m = len(a)
    s = State.new(m)
    cap = 5 if m <= 5 else 4
    history = []
    errors = 0
    for i in range(11):
        x, y = s.contract(a), s.contract(b)
        it = bounds(x, y, D, s.neg, cap)
        decision = 0
        if winner(*it[:2]):
            ll, hh = guard(a, b, D, history, min(1, i), cap)
            decision = winner(ll, hh)
        if decision or i == 10:
            break
        pair = select(s, x, y, it, "adaptive", None)
        if pair is None:
            break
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
    return name, model, errors, decision, len(history)


if __name__ == "__main__":
    index = {
        (r["case"], r["model"]): int(r["truth"])
        for r in csv.DictReader((B / "guard.csv").open())
    }
    rows = []
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for name, model, flips, pred, cost in pool.map(
            continue_case,
            [c for c in development() if c[0].endswith("_all")],
            chunksize=5,
        ):
            sign = index.pop((name, model))
            if flips <= 1:
                assert pred in (0, sign)
            rows.append(
                dict(
                    case=name,
                    model=model,
                    cost=cost,
                    flips=flips,
                    guarded=pred,
                    truth=sign,
                    correct=int(pred != 0 and pred == sign),
                    false=int(pred != 0 and pred != sign),
                )
            )
    assert not index
    table("guard_continue.csv", rows)
