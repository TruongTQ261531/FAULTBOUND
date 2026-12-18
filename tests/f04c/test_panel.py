import unittest
from random import Random

from f04c.star_audit import maximum
from f04c.transplant import join
from f04c import cover
from f04b.core import value


class Audit(unittest.TestCase):
    def test_star_penalty(self):
        # Missing -p for the residual unconstrained partition changes this by 2.
        self.assertEqual(maximum([0, 0], [0, 0], {1}, 2, 3), -4)
        rng = Random(404036)
        for n in range(2, 10):
            for _ in range(25):
                a, b = ([rng.randrange(10) for i in range(n)] for t in range(2))
                leaves = {1} | {i for i in range(2, n) if rng.randrange(2)}
                p, q = rng.randint(-3, 3), rng.randint(1, 4)
                g = cover.kernel(a, b, {(0, i) for i in leaves}, p, q, [0])
                self.assertEqual(
                    maximum(a, b, leaves, p, q), q * value(a, b, g) - p * len(g)
                )

    def test_join(self):
        raw = b"name,outcome,runtime\nA#f,FAIL,3\nB#g,FAIL,4\nP,PASS,2\n"
        labels = {"A.f": 0, "B.g": 1}
        status, rec = join(raw, labels)
        self.assertEqual((status, rec["D"], rec["z"]), ("eligible", 18, [0, 1]))
        self.assertEqual(join(raw + b"A.f,FAIL,1\n", labels)[0], "id")
        self.assertEqual(join(raw + b"X,FAIL,2\n", labels)[0], "mismatch")
        self.assertEqual(join(raw, dict(labels, X=2))[0], "mismatch")
        self.assertEqual(join(raw.replace(b"PASS", b"SKIP"), labels)[0], "verdict")
        self.assertEqual(join(raw.replace(b"PASS,2", b"PASS,-1"), labels)[0], "time")
