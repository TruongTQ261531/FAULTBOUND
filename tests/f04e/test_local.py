import unittest
from random import Random
from itertools import combinations
from f04e import solver as e
from test_partition import worlds, numerator


class Local(unittest.TestCase):
    def test_direct_deletion(self):
        a, b = [1, 2, 5, 3], [1, 4, 2, 3]
        edges = {(0, 2), (0, 3)}
        assert b[2] < b[3] <= a[3]
        w = e.kernel(a, b, edges, local=True)
        assert numerator(a, b, w, edges) == 1
        parts = list(worlds(3, {(0, 2)}))
        opt = max(numerator(a[:3], b[:3], p) for p in parts)
        assert opt == 0
        for p in parts:
            if numerator(a[:3], b[:3], p) == opt:
                next(g for g in p if 2 in g).append(3)
                assert numerator(a, b, p, edges) == 0

    def test_local_marginals(self):
        rng = Random(40405)
        for _ in range(500):
            n = rng.randint(2, 15)
            cover = list(range(rng.randint(0, min(n, 5))))
            a, b = [[rng.randint(-8, 8) for _ in range(n)] for _ in range(2)]
            p, q = rng.randint(-6, 6), rng.randint(1, 5)
            edges = {
                (u, v)
                for u, v in combinations(range(n), 2)
                if u in cover and rng.random() < 0.25
            }
            c, t, _, g = e.d.promote(a, b, edges, p, q, cover, "frontier")
            if not c:
                continue

            def check(local):
                reps = e.d.retain(a, b, c, t, g, q, "all")
                rows = list(e.slots(a, b, p, q, edges, c, reps, g, True, local))
                return e.losses(rows, len(c), False, True, local), rows

            assert check(False) == check(True)
