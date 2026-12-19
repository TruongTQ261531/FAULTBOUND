"""Independent score, membership, ranking and reduction checks."""

import importlib.util
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from random import Random
import unittest
from hypothesis import given, settings, strategies as st
from f04e import solver as e
from f04d.reduction import schedules

spec = importlib.util.spec_from_file_location(
    "supplied", Path("reference/F04E/check_f04d_partition.py")
)
supplied = importlib.util.module_from_spec(spec)
spec.loader.exec_module(supplied)


def graphs(n):
    pairs = list(combinations(range(n), 2))
    for bits in range(1 << len(pairs)):
        adj = [0] * n
        edges = set()
        for i in supplied.indices(bits):
            u, v = pairs[i]
            edges.add((u, v))
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        yield adj, edges


def covers(adj):
    for s in range(1 << len(adj)):
        if all(s >> i & 1 or not n & ~s for i, n in enumerate(adj)):
            yield list(supplied.indices(s))


def worlds(n, edges, answers=()):
    # Restricted growth strings, independent of the slot and contraction logic.
    def visit(z):
        if len(z) == n:
            if any(
                (z[i] == z[j]) != (v == "SAME")
                for (i, j), v in answers
                if v != "UNKNOWN"
            ):
                return
            yield [[i for i, x in enumerate(z) if x == y] for y in range(max(z) + 1)]
            return
        for c in range(max(z, default=-1) + 2):
            if all(z[i] != c for i in range(len(z)) if (i, len(z)) in edges):
                yield from visit(z + [c])

    yield from visit([])


def numerator(a, b, part, edges=(), answers=()):
    assert all(part) and sorted(i for block in part for i in block) == list(
        range(len(a))
    )
    pos = {i: k for k, g in enumerate(part) for i in g}
    assert all(pos[i] != pos[j] for i, j in edges)
    assert all(
        v == "UNKNOWN" or ((pos[i] == pos[j]) == (v == "SAME")) for (i, j), v in answers
    )
    return sum(min(b[i] for i in g) - min(a[i] for i in g) for g in part)


def verify_bounds(a, b, D, answers, **opts):
    vals = [F(numerator(a, b, w), D * len(w)) for w in worlds(len(a), set(), answers)]
    l, u, x, y = e.evidence(a, b, D, answers, **opts)
    assert (l, u) == (min(vals), max(vals))
    for w, target in ((x, l), (y, u)):
        assert F(numerator(a, b, w, answers=answers), D * len(w)) == target


class Verification(unittest.TestCase):
    def test_supplied_grid(self):
        rng = Random(20261219)
        cnt = wide = zero = 0
        for n in range(1, 6):
            for adj, edges in graphs(n):
                cover = min(covers(adj), key=len)
                a, b = [rng.sample(range(1, n + 1), n) for _ in range(2)]
                tied = [[rng.randrange(4) for _ in a] for _ in range(2)]
                for x, y, p, q in [
                    (a, b, 0, 1),
                    (b, a, 0, 1),
                    (a, b, 3, 2),
                    (b, a, -3, 2),
                    (*tied, 1, 3),
                    ([0] * n, [1] * n, 0, 1),
                ]:
                    target = supplied.brute(adj, x, y, p, q)
                    stt = {}
                    for mode, reduce in [
                        ("packed", True),
                        ("packed", False),
                        ("uniform", True),
                        ("direct", True),
                    ]:
                        w = e.kernel(
                            x,
                            y,
                            edges,
                            p,
                            q,
                            cover,
                            mode=mode,
                            reduce=reduce,
                            stats=stt,
                        )
                        assert q * numerator(x, y, w, edges) - p * len(w) == target
                    cnt += 1
                    wide += int(stt["h"] < n)
                    zero += int(target == 0)
        assert (cnt, wide, zero) == (6594, 6110, 398)
        print("grid x four engines/settings", cnt, wide, zero)

    def test_every_cover(self):
        count = 0
        for n in range(1, 5):
            for adj, edges in graphs(n):
                for a, b in product(list(product((0, 1), repeat=n)), repeat=2):
                    want = supplied.brute(adj, a, b, 0, 1)
                    for x in covers(adj):
                        w = e.kernel(a, b, edges, cover=x)
                        assert numerator(a, b, w, edges) == want
                        count += 1
        print("all binary coordinate pairs x graphs x covers through n=4", count)

    def test_coloring(self):
        count = 0
        for n in range(1, 6):
            for _, edges in graphs(n):
                chi = min(len(w) for w in worlds(n, edges))
                for ell in range(n + 1):
                    for strict in (False, True):
                        u = ell + int(strict)
                        a, b, D, neg = schedules(n, edges, u)
                        if strict:
                            a, b, D = (
                                [2 * r - 1 for r in a],
                                [2 * r - 1 for r in b],
                                2 * D,
                            )
                        part = e.kernel(a, b, neg)
                        score = numerator(a, b, part, neg)
                        assert score == (u - chi) * (2 if strict else 1)
                        assert (score > 0 if strict else score >= 0) == (chi <= ell)
                        if ell == chi:
                            upper = e.interval(a, b, D, neg)[1]
                            assert upper == F(
                                (u - chi) * (2 if strict else 1), D * (chi + 1)
                            )
                        count += 1
        print("color schedule sign checks", count)

    @settings(derandomize=True, deadline=None, max_examples=300, database=None)
    @given(st.data(), st.integers(1, 7))
    def test_properties(self, data, n):
        ids = list(range(n + 2))
        a, b = [data.draw(st.permutations(ids)) for _ in range(2)]
        z = data.draw(st.lists(st.integers(0, n - 1), min_size=n, max_size=n))
        answers = []
        for i, j in combinations(range(n), 2):
            t = data.draw(st.integers(0, 3))
            if t:
                answers.append(
                    (
                        (i, j),
                        "UNKNOWN"
                        if t == 1
                        else "SAME"
                        if z[i] == z[j]
                        else "DIFFERENT",
                    )
                )
        a0, b0 = [[o.index(i) + 1 for i in range(n)] for o in (a, b)]
        verify_bounds(a0, b0, n + 2, answers)
        c = data.draw(st.lists(st.integers(0, 5), min_size=n + 2, max_size=n + 2))
        c[-1] += 1
        x, y = [
            [sum(c[j] * 2 for j in o[: o.index(i)]) + c[i] for i in range(n)]
            for o in (a, b)
        ]
        verify_bounds(x, y, 2 * sum(c), answers)
        lo, hi, *_ = e.evidence(x, y, 2 * sum(c), answers)
        mul = 2**140
        assert e.evidence(
            [i * mul for i in y], [i * mul for i in x], 2 * sum(c) * mul, answers
        )[:2] == (-hi, -lo)

    @settings(derandomize=True, deadline=None, max_examples=250, database=None)
    @given(st.data(), st.integers(1, 7), st.integers(-12, 12), st.integers(1, 7))
    def test_signed(self, data, n, p, q):
        arr = st.lists(st.integers(-15, 15), min_size=n, max_size=n)
        x, y = data.draw(arr), data.draw(arr)
        edges = {pair for pair in combinations(range(n), 2) if data.draw(st.booleans())}
        cover = e.greedy_cover(edges)
        opt = max(q * numerator(x, y, w) - p * len(w) for w in worlds(n, edges))
        for red in (False, True):
            w = e.kernel(x, y, edges, p, q, cover, reduce=red, scale=red)
            assert q * numerator(x, y, w, edges) - p * len(w) == opt

    def test_boundary(self):
        for args in [
            ([], [], []),
            ([1], [1], [(0, 0)]),
            ([0], [1], [], 1, 0),
            ([1, 2], [1, 2], [(0, 1)], 0, 1, []),
        ]:
            with self.assertRaises(ValueError):
                e.kernel(*args)
        with self.assertRaises(ValueError):
            e.interval([0], [0], 0)
        with self.assertRaises(ValueError):
            e.evidence(
                [0] * 3,
                [1] * 3,
                1,
                [((0, 1), "SAME"), ((1, 2), "SAME"), ((0, 2), "DIFFERENT")],
            )
        a = [0, 2**300, 1]
        b = [2**299, 0, 4]
        with self.assertRaises(e.Limit):
            e.kernel(a, b, [], cover=range(3))
        verify_bounds(a, b, 2**301, [], mode="auto", cover=range(3))
        with self.assertRaises(e.Limit):
            e.kernel(a, b, [], cover=range(3), max_h=2)
        self.assertEqual(e.interval([0, 0], [0, 0], 1)[:2], (0, 0))
        # Negative p rewards more blocks. A bare score shift per block is unsafe.
        self.assertEqual(len(e.kernel([0, 0], [0, 0], [], p=-1)), 2)
        self.assertEqual(len(e.kernel([0, 0], [0, 0], [], p=1)), 1)
        # Uncharged OR can cover everything and reuse the profitable vertex.
        x, y = [1, 2, 3], [3, 2, 1]
        self.assertEqual(supplied.brute([0] * 3, x, y, 0, 1), 1)
        self.assertEqual(
            sum(
                min(y[i] for i in g) - min(x[i] for i in g)
                for g in [[0], [0], [0, 1, 2]]
            ),
            4,
        )
        # Single parity bit discards even multiplicities, including the optimum.
        self.assertEqual(e.packed([0, 0], [0, 0], 0), [0, 0])
        self.assertEqual(e.packed([0, 1], [0, 1], 2), [0, 1])
        self.assertEqual((2 * (1 << 1) + (1 << 2)) & (1 << 1), 0)


if __name__ == "__main__":
    unittest.main()
