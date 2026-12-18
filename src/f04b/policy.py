"""Score-guided query heuristics, never used to assert a relation."""

from itertools import combinations
from .core import labels

BASE = ("uniform", "fixed", "anchor", "rank", "cost", "witness", "leverage", "adaptive")
ABL = ("positive", "static", "reverse")
SMALL = ("split", "info", "ec2", "minimax", "worst", "expected")


def residual(a, b):
    gain = [max(0, y - x) for x, y in zip(a, b)]
    first = sorted(range(len(a)), key=lambda i: max(a[i], b[i]))[:3]
    c = [max(a[i], b[i]) for i in first]
    h = min(b) + sum(gain) - c[0]

    def drop(i, j):
        x, y = min(a[i], a[j]), min(b[i], b[j])
        new = min([max(x, y)] + [v for k, v in zip(first, c) if k != i and k != j])
        return gain[i] + gain[j] - max(0, y - x) + new - c[0]

    return h, drop


def select(state, a, b, interval, policy, rng):
    n = len(a)
    if n < 2:
        return

    def valid(i, j):
        return i != j and state.query(i, j) is not None

    if policy == "uniform":
        for _ in range(32):
            i, j = rng.sample(range(n), 2)
            if valid(i, j):
                return state.query(i, j)
        avail = [p for p in combinations(range(n), 2) if valid(*p)]
        if avail:
            return state.query(*rng.choice(avail))
        return
    if policy == "fixed":
        return next(
            (state.query(i, j) for i, j in combinations(range(n), 2) if valid(i, j)),
            None,
        )
    lo, hi, left, right, _ = interval
    if policy == "anchor":
        x, y = (b, a) if min(b) > min(a) else (a, b)
        for i in sorted(range(n), key=y.__getitem__):
            for j in sorted(range(n), key=lambda k: x[k] - y[k]):
                if valid(i, j):
                    return state.query(i, j)
        return
    if policy in ("cost", "rank"):

        def ranks(x):
            order = {v: i for i, v in enumerate(sorted(set(x)))}
            return [order[v] for v in x]

        if policy == "rank":
            a, b = ranks(a), ranks(b)
        order = sorted(range(n), key=lambda i: b[i] - a[i])
        best = None
        for i in order:
            for j in reversed(order):
                if valid(i, j):
                    val = (b[j] - a[j] - b[i] + a[i], -i, -j)
                    if best is None or val > best:
                        best = val
                    break
            if best and b[order[-1]] - a[order[-1]] - b[i] + a[i] < best[0]:
                break
        if best:
            return state.query(-best[1], -best[2])
        return
    l, r = labels(left), labels(right)
    h, f = residual(a, b)
    k, g = residual(b, a)
    # Bound candidate work on large suites by an outcome-blind shortlist.
    if n <= 24:
        pool = range(n)
    else:
        diff = [y - x for x, y in zip(a, b)]
        pool = set()
        for seq in (a, b, diff):
            order = sorted(range(n), key=seq.__getitem__)
            pool.update(order[:4] + order[-4:])
        pool = sorted(pool)
    best = None
    for i, j in combinations(pool, 2):
        if not valid(i, j):
            continue
        disagree = (l[i] == l[j]) != (r[i] == r[j])
        if policy == "witness":
            if disagree:
                return state.query(i, j)
            continue
        x, y = f(i, j), g(i, j)
        # Compare exact fractional depletion without a floating point tie.
        u, v = max(1, h), max(1, k)
        key = (
            x > h or y > k,
            disagree if policy != "leverage" else False,
            max(x * v, y * u),
            x * v + y * u,
        )
        if policy == "reverse":
            key += (i, j)
        if best is None or key > best[0]:
            best = key, i, j
    if best:
        return state.query(*best[1:])
    return select(state, a, b, interval, "fixed", rng)
