from fractions import Fraction as F
import unittest
from f06.gate4 import bounds, direction
from f05.adapter import VerificationError


class Means(unittest.TestCase):
    def test_case_and_macro_can_disagree(self):
        rows = [
            dict(case=i, project=p, lo=x, truth=x, hi=x)
            for i, (p, x) in enumerate([("x", "1/2"), ("x", "1/2"), ("y", "-3/4")])
        ]
        _, results = bounds(rows)
        self.assertEqual(results["case"], (F(1, 12),) * 3)
        self.assertEqual(results["macro_project"], (F(-1, 8),) * 3)
        self.assertEqual(direction(1, 2), "A")
        self.assertEqual(direction(-2, -1), "B")

    def test_zero_not_directional(self):
        for lo, hi in [(-1, 1), (0, 1), (-1, 0), (0, 0)]:
            self.assertEqual(direction(lo, hi), "uncertified")
        row = dict(case="case", project="p", lo="-1/3", truth="0", hi="1/5")
        with self.assertRaises(VerificationError):
            bounds([row, row])
        with self.assertRaises(VerificationError):
            bounds([dict(row, truth="1")])
