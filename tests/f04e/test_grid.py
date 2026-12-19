import unittest
from hypothesis import given, settings, strategies as st
from f04e.grid import compress, kernel
from test_partition import worlds, numerator


class Comparison(unittest.TestCase):
    @given(st.data(), st.integers(1, 6))
    @settings(max_examples=300, deadline=None, derandomize=True, database=None)
    def test_order(self, data, n):
        unit = 2 ** data.draw(st.integers(0, 300))
        vals = st.lists(st.integers(-5, 5), min_size=n, max_size=n)
        bias = data.draw(st.integers(-(2**100), 2**100))
        a = [v * unit for v in data.draw(vals)]
        b = [v * unit + bias for v in data.draw(vals)]
        q = data.draw(st.integers(1, 2**130))
        p = (
            q * bias
            + unit * data.draw(st.integers(-10 * q, 10 * q))
            + data.draw(st.integers(-1, 1))
        )
        x, y, r, s = compress(a, b, p, q)
        assert s <= 2 * n and abs(r) <= s * (20 * n + 1)
        # Include infeasible partitions as well. Order equivalence implies it
        # for every subfamily left by arbitrary conflicts.
        values = {(0, 0)}
        for w in worlds(n, ()):
            values.add(
                (
                    q * numerator(a, b, w) - p * len(w),
                    s * numerator(x, y, w) - r * len(w),
                )
            )
        seq = sorted(values)
        assert all(i < u and j < v for (i, j), (u, v) in zip(seq, seq[1:]))
        w = kernel(a, b, (), p, q, cover=range(min(n, 3)))
        assert q * numerator(a, b, w) - p * len(w) == max(
            q * numerator(a, b, z) - p * len(z) for z in worlds(n, ())
        )

    def test_boundaries(self):
        for k in (-1, 1):
            # A threshold within 2^-400 of a breakpoint must retain its side.
            a, b = [0, 0], [2, 2]
            den = 2**400
            for off in (0, k):
                w = kernel(a, b, (), 2 * den + off, den)
                if off:
                    self.assertEqual(len(w), 1 if off > 0 else 2)
                else:
                    self.assertEqual(compress(a, b, 2 * den, den)[2:], (0, 1))
