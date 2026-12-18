"""Exact threshold DP with compatible dump vertices on a vertex cover."""

from collections import defaultdict
from fractions import Fraction
from time import perf_counter_ns as now
from f04b.core import value, violated
from f04c.cover import greedy_cover
from f04c.matching import sweep
from f04c.solver import check


def promote(a, b, edges, p, q, cover, mode):
    x = sorted(cover)
    loc = {v: 1 << k for k, v in enumerate(x)}
    n = len(a)
    if len(loc) != len(x) or any(not 0 <= i < n for i in x):
        raise ValueError("invalid cover")
    neighbors = [0] * n
    for i, j in edges:
        if i not in loc and j not in loc:
            raise ValueError("uncovered edge")
        neighbors[i] |= loc.get(j, 0)
        neighbors[j] |= loc.get(i, 0)
    gain = [max(0, q * (b[i] - a[i]) - p) for i in range(n)]
    by_type = defaultdict(list)
    anchors = []
    dump = {}
    for i in sorted(
        (v for v in range(n) if v not in loc),
        key=lambda v: (b[v], -neighbors[v].bit_count(), v),
    ):
        if not gain[i] or mode == "types":
            target = next(
                (
                    j
                    for j in anchors
                    if neighbors[i] == neighbors[j]
                    or (mode != "types" and not neighbors[i] & ~neighbors[j])
                ),
                None,
            )
            if target is None:
                anchors.append(i)
                continue
            dump[i] = target
        by_type[neighbors[i]].append(i)
    return x + anchors, by_type, dump, gain


def independent(a, b, edges, p, q, core):
    bits = {i: 1 << h for h, i in enumerate(core)}
    conflicts = [0] * len(a)
    for i, j in edges:
        conflicts[i] |= bits.get(j, 0)
        conflicts[j] |= bits.get(i, 0)
    blocks = [None] * (1 << len(core))
    for s in range(1, len(blocks)):
        i = core[(s & -s).bit_length() - 1]
        rest = s & (s - 1)
        if conflicts[i] & rest or (rest and blocks[rest] is None):
            continue
        low, high = a[i], b[i]
        if rest:
            x, y, _ = blocks[rest]
            low, high = min(low, x), min(high, y)
        blocks[s] = low, high, q * (high - low) - p
    return blocks


def retain(a, b, core, types, gain, q, mode):
    levels = sorted(b[i] for i in core)
    for forbidden, group in types.items():
        if mode == "all":
            selected = range(len(group))
        else:
            selected = sweep(
                levels, [b[i] for i in group], [q * a[i] + gain[i] for i in group], q
            )
        for j in selected:
            yield group[j], forbidden


def transitions(blocks, reps, a, b, gain, q):
    full = len(blocks) - 1
    best = [None] * len(blocks)
    best[0] = 0
    trace = [None] * len(blocks)
    for i, forbidden in reps:
        # Descending target masks make all source entries pre-column values.
        costs = [None] * len(blocks)
        for s, block in enumerate(blocks):
            if not block or s & forbidden:
                continue
            x, y, w = block
            delta = q * (x - a[i] - max(0, y - b[i])) - gain[i]
            if delta > 0:
                costs[s] = w + delta
        if not any(v is not None for v in costs):
            continue
        for target in range(full, 0, -1):
            s = ok = target & ~forbidden
            while s:
                if costs[s] is not None and best[target ^ s] is not None:
                    v = best[target ^ s] + costs[s]
                    if best[target] is None or best[target] < v:
                        best[target], trace[target] = v, (s, i, trace[target ^ s])
                s = (s - 1) & ok
    # Complete with arbitrary bare blocks. A covered optimum can have its least
    # bit assigned, so a bare extension must not be anchored to that bit.
    for target in range(1, full + 1):
        s = target
        while s:
            if blocks[s]:
                v = best[target ^ s] + blocks[s][2]
                if best[target] is None or best[target] < v:
                    best[target], trace[target] = v, (s, None, trace[target ^ s])
            s = (s - 1) & target
    return best[full], trace[full]


def kernel(a, b, edges, p=0, q=1, cover=None, mode="frontier", stats=None):
    start = now()
    check(a, b, edges, p, q)
    if mode not in ("frontier", "types", "all"):
        raise ValueError(mode)
    if cover is None:
        cover = greedy_cover(edges)
    core, types, dump, gain = promote(a, b, edges, p, q, cover, mode)
    blocks = independent(a, b, edges, p, q, core)
    base = sum(gain[i] for group in types.values() for i in group)
    t1 = now()
    reps = list(retain(a, b, core, types, gain, q, mode))
    t2 = now()
    score, path = transitions(blocks, reps, a, b, gain, q)
    t3 = now()
    groups = []
    owner = {}
    while path:
        s, i, path = path
        group = [j for h, j in enumerate(core) if s >> h & 1]
        if i is not None:
            group.append(i)
        for j in group:
            owner[j] = len(groups)
        groups.append(group)
    for group in types.values():
        for i in group:
            if i in owner:
                continue
            if gain[i]:
                groups.append([i])
            else:
                groups[owner[dump[i]]].append(i)
    part = tuple(map(tuple, groups))
    if violated(part, edges) or q * value(a, b, part) - p * len(part) != score + base:
        raise ArithmeticError("invalid witness")
    if stats is not None:
        stats.update(
            prep=t1 - start,
            selection=t2 - t1,
            dp=t3 - t2,
            rebuild=now() - t3,
            k=len(cover),
            h=len(core),
            retained=len(reps),
        )
    return part


def interval(a, b, D, edges, solve=kernel):
    if type(D) != int or D <= 0:
        raise ValueError("normalization")

    def upper(x, y):
        p, q = 0, 1
        while True:
            part = solve(x, y, edges, p, q)
            v, k = value(x, y, part), len(part)
            if v * q == p * k:
                return Fraction(v, D * k), part
            p, q = v, k

    hi, right = upper(a, b)
    lo, left = upper(b, a)
    return -lo, hi, left, right, True
