from fractions import Fraction
from itertools import product, permutations
from math import lcm
import unittest
from f04d import solver
from f06.screen_cert import screen


def partitions(n):
    if n == 0:
        yield ()
        return
    for tail in partitions(n - 1):
        yield tail + ((n - 1,),)
        for j, block in enumerate(tail):
            yield tail[:j] + (block + (n - 1,),) + tail[j + 1 :]


def exhaustive(rows, m, D):
    worlds = list(partitions(m))
    scale = lcm(*range(1, m + 1))
    # Block means on a common integer lattice, computed without either solver.
    means = {
        a: [sum(min(a[i] for i in g) for g in p) * (scale // len(p)) for p in worlds]
        for a in rows
    }
    count = 0
    for a, b in product(rows, repeat=2):
        diffs = [y - x for x, y in zip(means[a], means[b])]
        lo, hi = min(diffs), max(diffs)
        got = solver.interval(a, b, D, frozenset())
        if not got[4] or got[:2] != (Fraction(lo, D * scale), Fraction(hi, D * scale)):
            raise AssertionError(("D vs partitions", a, b))
        cert = screen(a, b)
        exact = (
            "A"
            if lo > 0
            else "B" if hi < 0 else "proved_tie" if lo == hi == 0 else "defer"
        )
        comparable = all(x <= y for x, y in zip(a, b)) or all(
            x >= y for x, y in zip(a, b)
        )
        if (cert != "defer" or comparable) and cert != exact:
            raise AssertionError(("screen", a, b, cert, exact))
        count += 1
    return count


class Screen(unittest.TestCase):
    def test_equal_minimum(self):
        self.assertEqual(screen([1, 2], [1, 3]), "defer")
        self.assertEqual(screen([1, 3], [1, 2]), "defer")
        self.assertEqual(screen([1, 1], [1, 1]), "proved_tie")
        self.assertEqual(screen([1, 3], [2, 3]), "A")
        self.assertEqual(screen([2, 3], [1, 3]), "B")
        with self.assertRaises(ValueError):
            screen([], [])
        with self.assertRaises(ValueError):
            screen([1], [2, 3])

    def test_complete_ternary_grid(self):
        total = sum(
            exhaustive(list(product(range(3), repeat=m)), m, 2) for m in range(1, 6)
        )
        self.assertEqual(total, sum(9**m for m in range(1, 6)))

    def test_complete_paired_permutations(self):
        total = sum(
            exhaustive(list(permutations(range(1, m + 1))), m, m) for m in range(1, 6)
        )
        self.assertEqual(total, 1 + 4 + 36 + 576 + 14400)
