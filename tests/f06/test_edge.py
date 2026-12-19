import unittest
from fractions import Fraction as F
from f06.engine import suite, solve, extreme, decision, score


class Edge(unittest.TestCase):
    def test_both_tie_can_reverse(self):
        data = suite(([0, 1, 2, 3], [0, 2, 1, 3]), "APFD", [9, 1, 8, 2], [0, 1, 2])
        a, b, D, direct = data
        self.assertEqual((a, b, D), ((1, 2, 3), (1, 3, 2), 4))
        self.assertEqual(extreme(min(b) - min(a), sum(b) - sum(a)), "both_tie")
        for p, target in [([[0, 1], [2]], F(-1, 8)), ([[0, 2], [1]], F(1, 8))]:
            self.assertEqual(score(a, b, D, p), target)
            x, y = direct(p)
            self.assertEqual(x - y, target)
        result = solve(a, b, D, [], direct)[3]
        self.assertEqual(result[:2], (F(-1, 8), F(1, 8)))
        self.assertEqual(decision(*result[:2]), "unresolved")

    def test_pass_rank_and_zero_cost(self):
        orders = ([2, 0, 1], [0, 1, 2])
        for metric, want in [("APFD", F(-1, 3)), ("APFDc", F(-3, 5))]:
            a, b, D, scores = suite(orders, metric, [0, 2, 3], [0, 1])
            self.assertEqual(solve(a, b, D, [], scores)[3][:2], (want, want))

    def test_exclusive(self):
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                expected = (
                    "agreement"
                    if i * j == 1
                    else (
                        "opposing_signs"
                        if i * j == -1
                        else "one_tie" if i or j else "both_tie"
                    )
                )
                self.assertEqual(extreme(i, j), expected)
        self.assertEqual(decision(0, 0), "proved_tie")
        self.assertEqual(decision(-1, 0), "unresolved")
        self.assertEqual(decision(0, 1), "unresolved")
