"""Line-level cost-aware additional coverage under the F06 lock."""

from fractions import Fraction
import heapq
from .engine import require


def ca_add(contexts, cost):
    """Heap entries are upper bounds on live gains until a reset."""
    coverage = list(map(set, contexts))
    remaining = set(range(len(coverage)))
    require(
        len(cost) == len(remaining) and all(type(x) is int and x >= 0 for x in cost),
        "fixed costs",
    )
    seen = set()

    def entry(i):
        gain = len(coverage[i] - seen)
        # The first key places every positive free test in one top tier.
        return (
            0 if gain and cost[i] == 0 else 1,
            -Fraction(gain, cost[i]) if cost[i] else 0,
            i,
        )

    def rebuild():
        heap = [entry(i) for i in remaining]
        heapq.heapify(heap)
        return heap

    result = []
    heap = rebuild()
    while remaining:
        top = heapq.heappop(heap)
        i = top[-1]
        updated = entry(i)
        if top != updated:
            heapq.heappush(heap, updated)
            continue
        if top[:2] == (1, 0):
            if seen:
                seen.clear()
                heap = rebuild()
                continue
            # Even after reset every remaining set is empty.
            result.extend(sorted(remaining))
            break
        result.append(i)
        remaining.remove(i)
        seen.update(coverage[i])
    return result


def verify_ca(contexts, cost, order):
    """Independent incremental gain counts, integer cross-products and lexical ordinals."""
    require(sorted(order) == list(range(len(cost))), "CA permutation")
    owners = {}
    sizes = list(map(len, contexts))
    for i, lines in enumerate(contexts):
        for v in lines:
            owners.setdefault(v, []).append(i)
    available = list(range(len(cost)))
    gains = sizes[:]
    covered = set()

    def best():
        current = available[0]
        for i in available:
            g, h = gains[i], gains[current]
            if g and (not h or g * cost[current] > h * cost[i]):
                current = i
        return current

    for observed in order:
        wanted = best()
        if not gains[wanted]:
            gains = sizes[:]
            covered.clear()
            wanted = best()
        require(wanted == observed, "CA selection mismatch")
        available.remove(observed)
        for v in contexts[observed]:
            if v not in covered:
                covered.add(v)
                for j in owners[v]:
                    gains[j] -= 1
