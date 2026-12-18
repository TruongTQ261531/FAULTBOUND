"""Exact integer parametric optimizer. Vertices are current component indices."""

from dataclasses import dataclass
from fractions import Fraction
from heapq import nsmallest


def edge(i, j):
    return (i, j) if i < j else (j, i)


@dataclass(frozen=True)
class State:
    groups: tuple
    neg: frozenset = frozenset()
    unavailable: frozenset = frozenset()  # original ID pairs

    @classmethod
    def new(cls, n):
        if n < 1:
            raise ValueError("empty suite")
        return cls(tuple((i,) for i in range(n)))

    def query(self, i, j):
        if i == j or edge(i, j) in self.neg:
            return None
        for x in self.groups[i]:
            for y in self.groups[j]:
                if edge(x, y) not in self.unavailable:
                    return edge(x, y)

    def step(self, pair, answer):
        x, y = pair
        ids = {v: i for i, g in enumerate(self.groups) for v in g}
        i, j = edge(ids[x], ids[y])
        if answer == "UNKNOWN":
            return State(self.groups, self.neg, self.unavailable | {edge(x, y)})
        if answer == "DIFFERENT":
            if i == j:
                raise ValueError("negative inside equality closure")
            return State(self.groups, self.neg | {(i, j)}, self.unavailable)
        if answer != "SAME" or (i, j) in self.neg:
            raise ValueError("contradiction or invalid answer")
        if i == j:
            return self
        groups = list(self.groups)
        groups[i] = tuple(sorted(groups[i] + groups.pop(j)))

        def remap(u):
            return i if u == j else u - int(u > j)

        return State(
            tuple(groups),
            frozenset(edge(remap(u), remap(v)) for u, v in self.neg),
            self.unavailable,
        )

    def contract(self, values):
        return tuple(min(values[i] for i in g) for g in self.groups)


def value(a, b, partition):
    return sum(min(b[i] for i in g) - min(a[i] for i in g) for g in partition)


def labels(p):
    return {i: k for k, g in enumerate(p) for i in g}


def violated(p, neg):
    if not neg:
        return []
    ids = labels(p)
    return sorted((i, j) for i, j in neg if ids[i] == ids[j])


def linear(a, b, p, q):
    """F03-R threshold star. Maximize q*numerator - p*blocks."""
    j = b.index(min(b))
    gains = [max(0, (v - u) * q - p) for u, v in zip(a, b)]
    gains[j] = 0
    rep = min(range(len(a)), key=lambda i: a[i] * q + gains[i])
    gains[rep] = 0
    center = tuple(i for i, w in enumerate(gains) if not w)
    return (center,) + tuple((i,) for i, w in enumerate(gains) if w)


def kernel(a, b, neg, p, q, trim=True):
    """Endpoint subset DP with at most one outside representative per block."""
    if not neg:
        return linear(a, b, p, q)
    j = b.index(min(b))
    core = sorted({j} | {v for pair in neg for v in pair})
    r = len(core)
    free = sorted(set(range(len(a))) - set(core))
    gain = {i: max(0, q * (b[i] - a[i]) - p) for i in free}
    choices = []
    for mask in range(1, 1 << r):
        block = tuple(v for k, v in enumerate(core) if mask >> k & 1)
        if any(x in block and y in block for x, y in neg):
            continue
        low = min(a[i] for i in block)
        high = min(b[i] for i in block)
        choices.append((mask, block, low, high, q * (high - low) - p))
    # For a given b minimum, the ordering of improving donors is independent of a minimum.
    pool = set()
    if trim and len(free) > r:
        for h in {b[i] for i in core}:
            pool.update(
                nsmallest(
                    r, free, key=lambda i: q * (a[i] + max(0, h - b[i])) + gain[i]
                )
            )
    else:
        pool.update(free)
    best = {0: (0, ())}

    def put(m, w, path):
        if m not in best or best[m][0] < w:
            best[m] = (w, path)

    for i in sorted(pool):
        old = tuple(best.items())
        for mask, g, l, h, w in choices:
            plus = q * (l - a[i] - max(0, h - b[i])) - gain[i]
            if plus <= 0:
                continue
            for used, (v, path) in old:
                if not mask & used:
                    put(used | mask, v + w + plus, path + (g + (i,),))
    for used in range(1 << r):
        if used not in best:
            continue
        v, path = best[used]
        for mask, g, l, h, w in choices:
            if not mask & used:
                put(used | mask, v + w, path + (g,))
    optimum, path = best[(1 << r) - 1]
    used = {i for g in path for i in g}
    rest = [i for i in free if i not in used]
    dump = tuple(i for i in rest if not gain[i])
    part = tuple(g + dump if j in g else g for g in path) + tuple(
        (i,) for i in rest if gain[i]
    )
    assert q * value(a, b, part) - p * len(part) == optimum + sum(gain.values())
    return part


def upper(a, b, neg=frozenset(), cap=None, trim=True):
    """Return (upper in coordinate units, witness in relaxation, attained)."""
    if not a or len(a) != len(b) or any(type(x) != int for row in (a, b) for x in row):
        raise ValueError("aligned integer coordinates required")
    cuts = set()
    vertices = {b.index(min(b))}
    p, q = 0, 1
    while True:
        while True:
            part = kernel(a, b, cuts, p, q, trim)
            v, k = value(a, b, part), len(part)
            if v * q == k * p:
                break
            p, q = v, k
        bad = violated(part, neg)
        if not bad:
            return Fraction(v, k), part, True
        add = next(
            (e for e in bad if cap is None or len(vertices.union(e)) <= cap), None
        )
        if not add:
            return Fraction(v, k), part, False
        cuts.add(add)
        vertices.update(add)


def bounds(a, b, D, neg=frozenset(), cap=None):
    if type(D) != int or D <= 0:
        raise ValueError("positive denominator required")
    hi, ph, x = upper(a, b, neg, cap)
    lo, pl, y = upper(b, a, neg, cap)
    return -lo / D, hi / D, pl, ph, x and y


def winner(lo, hi):
    return 1 if lo > 0 else -1 if hi < 0 else 0


def midpoint(order, cost, failed):
    if len(set(order)) != len(order) or set(order) != set(cost):
        raise ValueError("IDs")
    if any(type(t) != int or t < 0 for t in cost.values()) or not sum(cost.values()):
        raise ValueError("costs")
    total = 0
    coords = {}
    for i in order:
        coords[i] = 2 * total + cost[i]
        total += cost[i]
    return tuple(coords[i] for i in failed), 2 * total
