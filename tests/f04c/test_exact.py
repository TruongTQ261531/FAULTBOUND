import itertools as it
import random
import unittest
from fractions import Fraction as F
from f04b import core
from f04c import solver, cover, generic, matching


def partitions(n, edges):
    def rec(i, groups):
        if i == n:
            yield groups
            return
        for k, g in enumerate(groups):
            if all((j, i) not in edges for j in g):
                yield from rec(i + 1, groups[:k] + (g + (i,),) + groups[k + 1 :])
        yield from rec(i + 1, groups + ((i,),))

    yield from rec(0, ())


def score(a, b, part, edges):
    assert sorted(it.chain.from_iterable(part)) == list(range(len(a)))
    assert all(not any(i in g and j in g for g in part) for i, j in edges)
    return sum(min(b[i] for i in g) - min(a[i] for i in g) for g in part)


def brute_match(mat, rows, cols):
    return min(
        (
            sum(mat[r][c] for r, c in zip(rows, choice))
            for choice in it.permutations(cols, len(rows))
            if all(mat[r][c] is not None for r, c in zip(rows, choice))
        ),
        default=None,
    )


class Exact(unittest.TestCase):
    def test_assignment(self):
        rng = random.Random(404031)
        total = possible = 0
        for case in range(600):
            r, m = rng.randint(1, 5), rng.randint(0, 7)
            if case % 2:
                mat = [
                    [rng.choice([None, -9, -1, 0, 0, 3, 10**65]) for _ in range(m)]
                    for _ in range(r)
                ]
            else:
                b = sorted(rng.randrange(7) for _ in range(m))
                rows = sorted(rng.randrange(8) for _ in range(r))
                p, q = rng.randint(-10, 10), rng.randint(1, 5)
                off = [max(q * rng.randrange(7), q * v - p) for v in b]
                mat = [[v + q * max(0, t - y) for y, v in zip(b, off)] for t in rows]
            sol = matching.hungarian(mat)
            chosen = [c for c in sol if c >= 0]
            self.assertEqual(len(chosen), len(set(chosen)))
            self.assertTrue(
                all(c < 0 or mat[i][c] is not None for i, c in enumerate(sol))
            )
            pools = [chosen]
            if case % 2 == 0 and m >= r:
                pools.append(matching.ordered(mat))
                pools.append(matching.sweep(rows, b, off, q))
            for k in range(1, r + 1):
                for subset in it.combinations(range(r), k):
                    total += 1
                    v = brute_match(mat, subset, range(m))
                    possible += int(v is not None)
                    for pool in pools:
                        self.assertEqual(v, brute_match(mat, subset, pool))
                    if k == r and v is not None:
                        self.assertEqual(v, sum(mat[i][j] for i, j in enumerate(sol)))
                        if len(pools) > 1:
                            self.assertEqual(
                                v, sum(mat[i][j] for i, j in enumerate(pools[1]))
                            )
        print("600 configurations, subsets", total, "real-feasible", possible)

    def verify(self, a, b, edges, p, q, cp):
        vals = [(score(a, b, s, edges), len(s)) for s in partitions(len(a), edges)]
        optimum = max(q * v - p * k for v, k in vals)
        intervals = [F(v, k) for v, k in vals]
        for m in ("sweep", "heap", "sort", "monge", "hungarian", "all"):
            part = solver.kernel(a, b, edges, p, q, m)
            self.assertEqual(q * score(a, b, part, edges) - p * len(part), optimum)
        for impl in [core, cover] + ([generic] if cp else []):
            part = impl.kernel(a, b, edges, p, q)
            self.assertEqual(q * score(a, b, part, edges) - p * len(part), optimum)
        for impl in (core, solver):
            lo, hi, pl, ph, tight = impl.bounds(a, b, 1, edges)
            self.assertTrue(tight)
            self.assertEqual((lo, hi), (min(intervals), max(intervals)))
            for t, part in [(lo, pl), (hi, ph)]:
                self.assertEqual(t, F(score(a, b, part, edges), len(part)))
        return len(vals)

    def test_graphs(self):
        count = worlds = 0
        for n in range(1, 6):
            pairs = list(it.combinations(range(n), 2))
            for bits in range(1 << len(pairs)):
                edges = {e for j, e in enumerate(pairs) if bits >> j & 1}
                a = [(bits + 3 * i) % 5 for i in range(n)]
                b = [(i * i + bits) % 3 for i in range(n)]
                worlds += self.verify(a, b, edges, (bits % 7) - 3, 3, True)
                count += 1
        print("labelled graphs", count, "partitions", worlds)

    def test_random(self):
        r = random.Random(404032)
        for t in range(240):
            n = r.randint(3, 7)
            edges = {
                e
                for e in it.combinations(range(n), 2)
                if r.random() < (0.15, 0.85)[t % 2]
            }
            if t % 6 == 2:
                edges = {(0, i) for i in range(1, n)}
            if t % 6 == 3:
                edges = {(i, i + 1) for i in range(0, n - 1, 2)}
            if t % 6 == 4:
                edges = {(0, 1)}
            if t % 6 == 5:
                edges = set()
            scale = 10**100 if t % 4 == 0 else 1
            a, b = ([r.randrange(8) * scale for _ in range(n)] for _ in range(2))
            self.verify(
                a, b, edges, r.randint(-30, 30) * scale, r.randint(1, 12), scale == 1
            )

    def test_constraints(self):
        s = (
            core.State.new(5)
            .step((0, 2), "DIFFERENT")
            .step((2, 4), "SAME")
            .step((0, 1), "SAME")
        )
        with self.assertRaises(ValueError):
            s.step((1, 4), "SAME")
        with self.assertRaises(ValueError):
            s.step((2, 4), "DIFFERENT")
        with self.assertRaises(ValueError):
            solver.kernel([0], [1], [(0, 0)])
        with self.assertRaises(ValueError):
            solver.kernel([0], [1], [], 1, 0)
        with self.assertRaises(ValueError):
            cover.kernel([0, 2], [1, 3], [(0, 1)], cover=[])
        a, D = core.midpoint(range(5), {0: 0, 1: 1, 2: 0, 3: 3, 4: 0}, range(5))
        b, _ = core.midpoint(range(4, -1, -1), {0: 0, 1: 1, 2: 0, 3: 3, 4: 0}, range(5))
        vals = [
            F(score(a, b, p, []), D * len(p))
            for p in partitions(5, {(0, 2)})
            if all(any(i in g and j in g for g in p) for i, j in [(2, 4), (0, 1)])
        ]
        self.assertEqual(
            (min(vals), max(vals)),
            solver.bounds(s.contract(a), s.contract(b), D, s.neg)[:2],
        )

    def test_sweep(self):
        r = random.Random(404034)
        for _ in range(1000):
            n = r.randint(1, 20)
            m = r.randint(n, 100)
            rows = sorted(r.randint(-100, 100) for _ in range(n))
            cols = sorted(r.randint(-100, 100) for _ in range(m))
            off = [r.randint(-100, 100) for _ in cols]
            q = r.randint(1, 25)
            mat = [[d + q * max(0, x - y) for y, d in zip(cols, off)] for x in rows]

            def total(seq):
                return sum(row[i] for row, i in zip(mat, seq, strict=True))

            self.assertEqual(
                total(matching.ordered(mat)), total(matching.sweep(rows, cols, off, q))
            )

    def test_nonuniversal(self):
        # Row B=0. Retaining column 1 from p=0 loses the optimum at p=4.
        a, b = [6, 0, 1], [0, 4, 1]
        self.assertEqual(matching.ordered([[4, 1]]), [1])
        self.assertEqual(matching.ordered([[0, 1]]), [0])
        for p in (0, 4):
            self.verify(a, b, set(), p, 1, True)
        # An arbitrary eligibility mask can destroy noncrossing.
        self.assertEqual(matching.hungarian([[None, 0], [0, None]]), [1, 0])
        # Optional optimum uses a different row than a full assignment.
        self.assertEqual(matching.hungarian([[2], [0]]), [-1, 0])
