"""Check the lower certificates independently as Boolean hitting set instances."""

from itertools import combinations
import json
import unittest
from ortools.sat.python import cp_model
from f04b import core
from f04c import solver as old
from f04d.utility import cases, ROOT, sign
from f04d import solver


def numerator(a, b, w):
    blocks = {}
    for i, k in enumerate(w):
        blocks.setdefault(k, []).append(i)
    return sum(min(b[i] for i in g) - min(a[i] for i in g) for g in blocks.values())


class Evidence(unittest.TestCase):
    def test_minima(self):
        data = {
            name: coords
            for panel, _, name, _, t, coords in cases()
            if panel.startswith("held-") and t == 0
        }
        results = json.loads((ROOT / "minimum.json").read_text())
        self.assertEqual(len(results), 28)
        for row in results:
            a, b, D, z = data.pop(row["case"])
            n = len(z)
            truth = sign(numerator(a, b, z))
            candidate = row["answers"]
            if candidate is not None:
                s = core.State.new(n)
                for i, j in candidate:
                    s = s.step((i, j), "SAME" if z[i] == z[j] else "DIFFERENT")
                lo, hi = old.bounds(s.contract(a), s.contract(b), D, s.neg, "sweep")[:2]
                self.assertEqual(core.winner(lo, hi), truth)
            budget = 3 if candidate is None else len(candidate) - 1
            if budget < 0:
                continue
            model = cp_model.CpModel()
            q = {
                (i, j): model.NewBoolVar(f"x{i}_{j}")
                for i, j in combinations(range(n), 2)
            }
            model.Add(sum(q.values()) <= budget)
            for w in row["counterworlds"]:
                self.assertEqual(len(w), n)
                self.assertLessEqual(numerator(a, b, w) * truth, 0)
                model.AddBoolOr(
                    [v for (i, j), v in q.items() if (z[i] == z[j]) != (w[i] == w[j])]
                )
            sat = cp_model.CpSolver()
            sat.parameters.num_search_workers = 1
            self.assertEqual(sat.Solve(model), cp_model.INFEASIBLE, row["case"])
        self.assertFalse(data)

    def test_dump_obstructions(self):
        # Vertex 1 may join 0. A later 2 cannot follow, even at tied b.
        a = b = [0, 0, 0]
        c, _, _, _ = solver.promote(a, b, {(0, 2)}, 1, 1, [0], "frontier")
        self.assertEqual(c, [0, 2])
        self.assertTrue(core.violated(((0, 1, 2),), {(0, 2)}))
        # Having fewer forbidden neighbors cannot compensate for an earlier b.
        a = [8, 7, 7]
        b = [9, 3, 8]
        c, _, _, _ = solver.promote(a, b, {(0, 2)}, 2, 1, [0], "frontier")
        self.assertEqual(c, [0, 1, 2])
        self.assertEqual(core.value(a, b, ((2,),)), 1)
        self.assertEqual(core.value(a, b, ((1, 2),)), -4)
