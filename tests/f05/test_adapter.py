from fractions import Fraction as F
import unittest
from unittest.mock import patch
from f05 import adapter as ad


class Adapter(unittest.TestCase):
    def test_locked_mixed(self):
        import json
        from pathlib import Path

        result = ad.replay()
        self.assertEqual(
            json.loads(json.dumps(result)),
            json.loads(Path("results/F05/adapter.json").read_text()),
        )
        self.assertEqual(len(result["budgets"][-1]["components"]), 5)

    def test_raw_transitive(self):
        a, b = (9, 5, 3, 7, 1), (4, 10, 12, 11, 13)
        transcript = [
            ((0, 3), "DIFFERENT"),
            ((1, 3), "SAME"),
            ((1, 4), "SAME"),
            ((0, 2), "UNKNOWN"),
        ]
        state, x, y, res, w = ad.checked(a, b, 24, transcript)
        self.assertEqual(x, (9, 1, 3))
        self.assertEqual(y, (4, 10, 12))
        self.assertEqual(state.neg, {(0, 1)})
        self.assertEqual(state.unavailable, {(0, 2)})
        worlds = [[[0], [1, 3, 4], [2]], [[0, 2], [1, 3, 4]], [[0], [1, 2, 3, 4]]]
        vals = [ad.score(a, b, 24, p) for p in worlds]
        self.assertEqual(res[:2], (min(vals), max(vals)))
        with self.assertRaises(ad.VerificationError):
            ad.checked(a, b, 24, transcript + [((0, 4), "SAME")])

    def test_reject_witness(self):
        for part in [((0,),), ((0, 1), (1,)), ((0, 1),), ((0,), (1,))]:
            with self.assertRaises(ad.VerificationError):
                ad.validate(part, [0, 1], [1, 0], 2, [((0, 1), "DIFFERENT")], F(1))
        with patch.object(
            ad.d, "interval", return_value=(F(0), F(0), ((0, 1),), ((0, 1),), True)
        ):
            with self.assertRaises(ad.VerificationError):
                ad.checked([3, 1], [1, 1], 4, [])
