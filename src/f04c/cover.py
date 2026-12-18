"""An alternative FPT algorithm parameterized by a vertex cover, not endpoints."""

from f04b.core import value
from .solver import check


def greedy_cover(edges):
    # Both endpoints of a maximal matching give a 2-approximation.
    cover = set()
    for i, j in sorted(edges):
        if i not in cover and j not in cover:
            cover.update((i, j))
    # Remove redundant vertices, low degree first.
    for i in sorted(cover, key=lambda i: (sum(i in e for e in edges), i)):
        if all(x in cover - {i} or y in cover - {i} for x, y in edges):
            cover.remove(i)
    return sorted(cover)


def partitions(vertices, adj):
    groups = []

    def visit(h):
        if h == len(vertices):
            yield tuple(tuple(g) for g in groups)
            return
        i = vertices[h]
        for g in groups:
            if adj[i].isdisjoint(g):
                g.append(i)
                yield from visit(h + 1)
                g.pop()
        groups.append([i])
        yield from visit(h + 1)
        groups.pop()

    yield from visit(0)


def sweep(a, b, p, q, groups, free, adj):
    k = len(groups)
    low = [min(a[i] for i in g) for g in groups]
    high = [min(b[i] for i in g) for g in groups]
    # A bit for each touched block, one for each outside a-witness.
    # sink=0 absent, 1 open and owes an a-witness, 2 complete.
    dp = {(0, 0, 0): (sum(q * (y - x) - p for x, y in zip(low, high)), None)}
    for i in free:
        nxt = {}

        def put(key, val, j):
            if key not in nxt or nxt[key][0] < val:
                nxt[key] = (val, (i, j, path))

        available = [
            (j, 1 << j, q * min(0, b[i] - high[j]), q * (low[j] - a[i]))
            for j, g in enumerate(groups)
            if adj[i].isdisjoint(g)
        ]
        for (t, w, s), (v, path) in dp.items():
            put((t, w, s), v + q * (b[i] - a[i]) - p, -1)
            start = v if s else v + q * b[i] - p
            put((t, w, s or 1), start, k)
            if s != 2:
                put((t, w, 2), start - q * a[i], k)
            for j, bit, loss, gain in available:
                new = v if t & bit else v + loss
                put((t | bit, w, s), new, j)
                if gain > 0 and not w & bit:
                    put((t | bit, w | bit, s), new + gain, j)
        dp = nxt
    return max((row for (_, _, s), row in dp.items() if s != 1), key=lambda row: row[0])


def kernel(a, b, edges, p=0, q=1, cover=None):
    check(a, b, edges, p, q)
    vertices = greedy_cover(edges) if cover is None else sorted(cover)
    used = set(vertices)
    if (
        len(used) != len(vertices)
        or not used <= set(range(len(a)))
        or any(used.isdisjoint(e) for e in edges)
    ):
        raise ValueError("not a vertex cover")
    adj = [set() for _ in a]
    for i, j in edges:
        adj[i].add(j)
        adj[j].add(i)
    free = sorted(set(range(len(a))) - used, key=lambda i: (b[i], i))
    best = None
    for groups in partitions(vertices, adj):
        v, path = sweep(a, b, p, q, groups, free, adj)
        if best is None or v > best:
            best, record, blocks = v, path, groups
    part = list(map(list, blocks)) + [[]]
    while record:
        i, j, record = record
        if j < 0:
            part.append([i])
        else:
            part[j].append(i)
    part = tuple(tuple(g) for g in part if g)
    if q * value(a, b, part) - p * len(part) != best:
        raise ArithmeticError("invalid cover witness")
    return part
