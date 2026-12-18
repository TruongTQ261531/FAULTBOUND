"""Sharp paired APFD/APFDc differences over partitions of observed failures."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as Q


@dataclass(frozen=True)
class Extremum:
    value: Q
    singleton_count: int
    swapped_out: int | None = None


@dataclass(frozen=True)
class BoundCurve:
    order: tuple[int, ...]
    extrema: tuple[Extremum, ...]

    def witness(self, k):
        """Reconstruct one attaining partition for the requested fault count."""
        if not 1 <= k <= len(self.extrema):
            raise ValueError("fault count outside 1..m")
        point = self.extrema[k - 1]
        singletons = set(self.order[:point.singleton_count])
        if point.swapped_out is not None:
            singletons.remove(point.swapped_out)
            singletons.add(self.order[point.singleton_count])
        central = tuple(i for i in range(len(self.extrema)) if i not in singletons)
        return tuple((i,) for i in range(len(self.extrema)) if i in singletons) + (central,)


def upper_curve(a, b):
    """Return upper bound values and compact witnesses for all k in 1..m."""
    if len(a) != len(b) or not a:
        raise ValueError("two equal-sized nonempty coordinate vectors are required")
    size = len(a)
    anchor = min(range(size), key=lambda i: (b[i], i))
    delta = [b[i] - a[i] for i in range(size)]
    order = tuple(sorted((i for i in range(size) if i != anchor),
                         key=lambda i: (-delta[i], i)))
    suffix_min = [a[anchor]] * size
    for t in range(size - 2, -1, -1):
        suffix_min[t] = min(suffix_min[t + 1], a[order[t]])
    prefix_sum = 0
    prefix_argmin = None
    extrema = []
    for t in range(size):
        best = b[anchor] + prefix_sum - suffix_min[t]
        swapped_out = None
        if t < len(order):
            next_index = order[t]
            if prefix_argmin is not None:
                swapped = b[anchor] + prefix_sum + delta[next_index] - b[prefix_argmin]
                if swapped > best:
                    best, swapped_out = swapped, prefix_argmin
            prefix_sum += delta[next_index]
            if prefix_argmin is None or b[next_index] < b[prefix_argmin]:
                prefix_argmin = next_index
        extrema.append(Extremum(Q(best, t + 1), t, swapped_out))
    return BoundCurve(order, tuple(extrema))


@dataclass(frozen=True)
class Bounds:
    reversed_upper: BoundCurve
    upper: BoundCurve

    def at(self, k):
        if not 1 <= k <= len(self.upper.extrema):
            raise ValueError("fault count outside 1..m")
        return -self.reversed_upper.extrema[k - 1].value, self.upper.extrema[k - 1].value

    def global_interval(self):
        return (-max(point.value for point in self.reversed_upper.extrema),
                max(point.value for point in self.upper.extrema))

    def global_witnesses(self):
        lo = max(self.reversed_upper.extrema, key=lambda point: point.value)
        hi = max(self.upper.extrema, key=lambda point: point.value)
        return (self.reversed_upper.witness(lo.singleton_count + 1),
                self.upper.witness(hi.singleton_count + 1))


def bounds(a, b):
    return Bounds(upper_curve(b, a), upper_curve(a, b))


def value(a, b, partition):
    return Q(sum(min(b[i] for i in group) - min(a[i] for i in group)
                 for group in partition), len(partition))
