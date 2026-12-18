from itertools import combinations, product
import unittest
from f04b.tree import assignments, score
from f04c.policies import Decision, POLICIES


class Budget(unittest.TestCase):
    def test_prior(self):
        # Independent depth-2 optimization by listing all root / left / right tests.
        a, b = (1, 2, 3, 4), (1, 3, 2, 5)
        t = Decision(a, b, 6)
        pairs = list(combinations(range(4), 2))

        def count(plan):
            leaves = [[] for i in range(4)]
            for z in assignments(4):

                def ask(k):
                    x, y = plan[k]
                    return int(z[x] == z[y])

                branch = ask(0)
                leaves[2 * branch + ask(1 + branch)].append(score(a, b, z))
            return sum(len(l) for l in leaves if l and (min(l) > 0 or max(l) < 0))

        expected = max(map(count, product(pairs, repeat=3)))
        self.assertEqual(expected, t.solve(t.world.all, 2)[0])
        results = [
            t.trajectory("test", z, [10] * 4, "optimal", 2) for z in assignments(4)
        ]
        self.assertEqual(expected, sum(r["correct"] for r in results))

    def test_retire_and_cost(self):
        t = Decision((3, 0, 4, 5), (2, 4, 0, 1), 8)
        for pol in POLICIES:
            for seed in range(12):
                for regime in ("clean", "missing", "flip"):
                    r = t.trajectory(
                        "demo", (0, 0, 1, 1), [20] * 4, pol, 4, seed, regime
                    )
                    pairs = [x[:2] for x in r["log"].split()]
                    self.assertEqual(len(set(pairs)), len(pairs))
                    self.assertEqual(len(set("".join(pairs))) * 10, r["cost_ns"])
                    if regime != "flip":
                        self.assertEqual(0, r["false"])
                    half = t.trajectory(
                        "demo", (0, 0, 1, 1), [20] * 4, pol, 4, seed, regime, half=True
                    )
                    self.assertLessEqual(half["cost_ns"], 20)
