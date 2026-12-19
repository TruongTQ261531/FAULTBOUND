"""Remove common offsets and scales. Compress the exact threshold to its order cell."""

from fractions import Fraction as F
from math import gcd
from . import solver as e


def compress(a, b, p, q):
    """Return a small comparison-equivalent instance, never a rounded score."""
    n = len(a)
    x, y = min(a), min(b)
    unit = gcd(*(v - x for v in a), *(v - y for v in b)) or 1
    A = tuple((v - x) // unit for v in a)
    B = tuple((v - y) // unit for v in b)
    # All breakpoints for pairwise comparisons (including the zero line)
    # have denominator <= n and absolute value <= 2 n times the largest span.
    cut = F(p - q * (y - x), q * unit)
    end = 2 * n * max(max(A), max(B)) + 1
    if abs(cut) > end:
        cut = F(end if cut > 0 else -end)
    elif cut.denominator > n:
        j, k = cut.numerator, cut.denominator
        low = max(F(j * d // k, d) for d in range(1, n + 1))
        high = min(F(j * d // k + 1, d) for d in range(1, n + 1))
        cut = F(low.numerator + high.numerator, low.denominator + high.denominator)
    return A, B, cut.numerator, cut.denominator


def kernel(a, b, edges, p=0, q=1, **opts):
    edges = frozenset(edges)
    e.check(a, b, edges, p, q)
    x, y, r, s = compress(a, b, p, q)
    return e.kernel(x, y, edges, r, s, **opts)
