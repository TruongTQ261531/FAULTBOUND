"""Finite exact three-label decision trees, independent of mixed extrema."""

from functools import lru_cache
from itertools import combinations
from math import log2
from fractions import Fraction


def assignments(n):
    def visit(seq):
        if len(seq) == n:
            yield seq
        else:
            for k in range(max(seq) + 2):
                yield from visit(seq + (k,))

    yield from visit((0,))


def score(a, b, z):
    groups = [[] for _ in range(max(z) + 1)]
    for i, c in enumerate(z):
        groups[c].append(i)
    return Fraction(
        sum(min(b[i] for i in g) - min(a[i] for i in g) for g in groups), len(groups)
    )


class Tree:
    def __init__(self, a, b):
        self.z = list(assignments(len(a)))
        self.s = [score(a, b, z) for z in self.z]
        self.all = (1 << len(self.z)) - 1
        self.masks = {
            p: sum(1 << k for k, z in enumerate(self.z) if z[p[0]] == z[p[1]])
            for p in combinations(range(len(a)), 2)
        }
        self.classes = [
            sum(1 << k for k, x in enumerate(self.s) if (x > 0) - (x < 0) == v)
            for v in (-1, 0, 1)
        ]
        self.solve = lru_cache(None)(self._solve)
        self.width = lru_cache(None)(self._width)

    def _width(self, m):
        vals = [x for i, x in enumerate(self.s) if m >> i & 1]
        return max(vals) - min(vals)

    def choices(self, m):
        for pair, mask in self.masks.items():
            u = m & mask
            if u and u != m:
                yield pair, u, m ^ u

    def counts(self, m):
        return [(c & m).bit_count() for c in self.classes]

    def _solve(self, m, mode):
        if any(m & c == m for c in self.classes):
            return (0, None)

        def cost(p, u, v):
            x, y = self.solve(u, mode)[0], self.solve(v, mode)[0]
            return (
                1 + (max(x, y) if mode == "worst" else x + y + (m.bit_count() - 1)),
                p,
            )

        # Expected mode stores the total path length over all surviving hypotheses.
        return min(cost(*args) for args in self.choices(m))

    def pick(self, m, mode):
        if mode in ("worst", "expected"):
            return self.solve(m, mode)[1]

        def impurity(x):
            n = x.bit_count()
            if mode == "info":
                return n * log2(n) - sum(k * log2(k) for k in self.counts(x) if k)
            counts = self.counts(x)
            return n * (n * n - sum(k * k for k in counts))

        def key(item):
            p, u, v = item
            if mode == "split":
                return max(u.bit_count(), v.bit_count()), p
            if mode == "minimax":
                return max(self.width(u), self.width(v)), p
            return impurity(u) + impurity(v), p

        return min(self.choices(m), key=key)[0]
