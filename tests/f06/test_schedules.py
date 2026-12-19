import unittest
import random
from f06.schedules import ca_add, verify_ca
from f05.adapter import VerificationError


class Schedules(unittest.TestCase):
    def test_free_and_reset(self):
        cov = [[], [1], [1, 2], [2, 3], [1, 2, 3]]
        costs = [0, 0, 0, 1, 2]
        # The first free test wins the infinity tie, then the second adds a line.
        self.assertEqual(ca_add(cov, costs), [1, 2, 3, 4, 0])
        self.assertEqual(
            ca_add([[1, 2, 3], [1], [1, 2], []], [1, 3, 2, 0]), [0, 2, 1, 3]
        )
        self.assertEqual(ca_add([[], [], []], [2, 0, 1]), [0, 1, 2])

    def test_integer_precision(self):
        self.assertEqual(ca_add([[1], [2]], [2**70 + 1, 2**70]), [1, 0])
        with self.assertRaises(VerificationError):
            verify_ca([[1], [2]], [2**70 + 1, 2**70], [0, 1])

    def test_arbitrary_contexts(self):
        rng = random.Random(6578)
        for _ in range(160):
            lines = [[j for j in range(9) if rng.randrange(4) == 0] for _ in range(13)]
            cost = [rng.randrange(5) for _ in lines]
            verify_ca(lines, cost, ca_add(lines, cost))
