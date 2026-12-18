import itertools as it
import random
import unittest
from fractions import Fraction as F
from f04d.coalitions import odp
from f04b import core
from f04c import solver as old, cover, generic
from f04d import solver, reduction
from ortools.sat.python import cp_model


def worlds(n, edges):
    def extend(i, part):
        if i == n:
            yield part
            return
        for h, g in enumerate(part):
            if all((v, i) not in edges for v in g):
                yield from extend(i + 1, part[:h] + [g + [i]] + part[h + 1 :])
        yield from extend(i + 1, part + [[i]])

    yield from extend(0, [])


def objective(a, b, part, edges):
    assert sorted(it.chain.from_iterable(part)) == list(range(len(a)))
    assert all(not (i in g and j in g) for i, j in edges for g in part)
    return sum(min(b[v] for v in g) - min(a[v] for v in g) for g in part)


def can_color(n, edges, k):
    model = cp_model.CpModel()
    c = [model.new_int_var(0, k - 1, f"v{i}") for i in range(n)]
    for i in range(k):
        model.add(c[i] == i)
    for i, j in edges:
        model.add(c[i] != c[j])
    engine = cp_model.CpSolver()
    engine.parameters.num_search_workers = 1
    ret = engine.solve(model)
    assert ret in (cp_model.OPTIMAL, cp_model.INFEASIBLE)
    return ret == cp_model.OPTIMAL


class Tests(unittest.TestCase):
    def verify(self, a, b, e, p, q, cp=False):
        vals = [(objective(a, b, g, e), len(g)) for g in worlds(len(a), e)]
        best = max(q * v - p * k for v, k in vals)
        for mode in ("all", "types", "frontier"):
            part = solver.kernel(a, b, e, p, q, mode=mode)
            self.assertEqual(q * objective(a, b, part, e) - p * len(part), best)
        for fn in [odp, core.kernel, old.kernel, cover.kernel] + (
            [generic.kernel] if cp else []
        ):
            part = fn(a, b, e, p, q)
            self.assertEqual(q * objective(a, b, part, e) - p * len(part), best)
        vals = [F(v, k) for v, k in vals]
        l, h, left, right, _ = solver.interval(a, b, 1, e)
        self.assertEqual((min(vals), max(vals)), (l, h))
        for x, part in [(l, left), (h, right)]:
            self.assertEqual(x, F(objective(a, b, part, e), len(part)))
        return len(vals)

    def test_graphs(self):
        graphs = parts = 0
        for n in range(1, 6):
            pairs = list(it.combinations(range(n), 2))
            for mask in range(1 << len(pairs)):
                e = {pair for j, pair in enumerate(pairs) if mask >> j & 1}
                a = [(i * 3 + mask) % 7 for i in range(n)]
                b = [(i + mask**2) % 4 for i in range(n)]
                parts += self.verify(a, b, e, mask % 9 - 4, 3, True)
                graphs += 1
        print("graphs", graphs, "partitions", parts)

    def test_random(self):
        rng = random.Random(40404)
        for t in range(220):
            n = rng.randrange(2, 9)
            k = rng.randrange(1, min(n, 5))
            edges = {
                (i, j)
                for i, j in it.combinations(range(n), 2)
                if i < k and rng.random() < (t % 5 + 1) / 5
            }
            w = 10**75 if t % 11 == 0 else 1
            a, b = ([rng.randrange(9) * w for i in range(n)] for _ in range(2))
            self.verify(
                a, b, edges, rng.randrange(-7, 8) * w, rng.randrange(1, 6), w == 1
            )

    def test_merge_counterexample(self):
        # Both colorings of the same prefixes have zero minima and two blocks.
        a = b = [0] * 5
        e = {(0, 4), (1, 4)}
        v1, _ = cover.sweep(a, b, 1, 1, ((0, 1), (2, 3)), [4], [set()] * 4 + [{0, 1}])
        v2, _ = cover.sweep(a, b, 1, 1, ((0, 2), (1, 3)), [4], [set()] * 4 + [{0, 1}])
        self.assertEqual((v1, v2), (-2, -3))
        # Forcing a nonpositive vertex into an earlier, less restricted type fails.
        x = [0, 0, 0]
        with self.assertRaises(ValueError):
            solver.kernel(x, x, {(0, 2)}, 1, 1, cover=[])
        s = core.State.new(4).step((0, 3), "SAME").step((3, 2), "DIFFERENT")
        with self.assertRaises(ValueError):
            s.step((0, 2), "SAME")
        A, D = core.midpoint(range(4), dict(enumerate([0, 4, 0, 3])), range(4))
        B, _ = core.midpoint(range(3, -1, -1), dict(enumerate([0, 4, 0, 3])), range(4))
        scores = [
            F(objective(A, B, p, {}), len(p) * D)
            for p in worlds(4, {(2, 3)})
            if any(0 in g and 3 in g for g in p)
        ]
        self.assertEqual(
            solver.interval(s.contract(A), s.contract(B), D, s.neg)[:2],
            (min(scores), max(scores)),
        )

    def test_reduction(self):
        rng = random.Random(404042)
        counts = [0, 0]
        for k in range(100):
            n = rng.randrange(1, 8)
            clauses = [
                [
                    rng.choice((-1, 1)) * rng.randint(1, n)
                    for i in range(rng.randint(1, 3))
                ]
                for j in range(rng.randint(2, 20))
            ]
            truth = any(
                all(any((z[abs(x) - 1] == (x > 0)) for x in c) for c in clauses)
                for z in it.product(range(2), repeat=n)
            )
            counts[int(truth)] += 1
            total, e, h, d = reduction.graph(n, clauses, 1 + k % 2)
            self.assertTrue(all(i < h for i, j in e))
            self.assertEqual(truth, can_color(total, e, d))
        print("3CNF unsat/sat", counts)
        for n in range(1, 6):
            pairs = list(it.combinations(range(n), 2))
            for mask in range(1 << len(pairs)):
                e = {pair for j, pair in enumerate(pairs) if mask >> j & 1}
                chrom = min(len(z) for z in worlds(n, e))
                for t in (2, 3):
                    a, b, D, conf = reduction.schedules(n, e, t)
                    p = solver.kernel(a, b, conf)
                    self.assertEqual(objective(a, b, p, conf), t - chrom)
                    self.assertEqual(
                        solver.interval(a, b, D, conf)[1], F(t - chrom, D * (1 + chrom))
                    )
        print("2198 scheduled reductions verified")

    def test_repeated_types(self):
        r = random.Random(404043)
        for i in range(70):
            n = 35
            edges = {(j, v) for v in range(2, n) for j in (0, 1) if v % 3 != j}
            a, b = ([r.randrange(55) for _ in range(n)] for _ in range(2))
            p, q = r.randint(-7, 12), r.randrange(1, 6)
            val = lambda part: q * objective(a, b, part, edges) - p * len(part)
            self.assertEqual(
                val(solver.kernel(a, b, edges, p, q)),
                val(cover.kernel(a, b, edges, p, q)),
            )
