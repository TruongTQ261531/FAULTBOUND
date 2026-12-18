"""Endpoint optimizer. Input vertices are already SAME-contracted."""

from fractions import Fraction
from time import perf_counter_ns as clock
from f04b.core import linear, value, violated
from .matching import select, sweep


def check(a, b, edges, p, q):
    if (
        not a
        or len(a) != len(b)
        or q <= 0
        or any(type(x) != int for row in (a, b, (p, q)) for x in row)
    ):
        raise ValueError("aligned integer data and positive denominator required")
    if any(not 0 <= i < j < len(a) for i, j in edges):
        raise ValueError("edges require 0 <= i < j < n")


def prepare(a, b, edges):
    """Reusable across thresholds for fixed orientation and graph."""
    root = min(range(len(b)), key=b.__getitem__)
    vertices = {root} | {x for e in edges for x in e}
    core = sorted(vertices, key=lambda i: (b[i], i))
    free = sorted((i for i in range(len(a)) if i not in vertices), key=b.__getitem__)
    r = len(core)
    loc = {v: i for i, v in enumerate(core)}
    adj = [0] * r
    for i, j in edges:
        adj[loc[i]] |= 1 << loc[j]
        adj[loc[j]] |= 1 << loc[i]
    size = 1 << r
    minimum = [None] * size
    # buckets of independent masks by first (smallest b) vertex
    blocks = [[] for _ in core]
    for mask in range(1, size):
        k = (mask & -mask).bit_length() - 1
        rem = mask & (mask - 1)
        if rem & adj[k] or (rem and minimum[rem] is None):
            continue
        minimum[mask] = min(a[core[k]], minimum[rem]) if rem else a[core[k]]
        blocks[k].append(mask)
    # Only visit disjoint, anchored transitions. Store O(3^r) arcs.
    arcs = [None] * size
    for left in range(1, size):
        h = (left & -left).bit_length() - 1
        options = []
        # Iterate the smaller family to exploit dense conflict graphs.
        if len(blocks[h]) < 1 << (left.bit_count() - 1):
            options = [s for s in blocks[h] if s & left == s]
        else:
            bit = 1 << h
            sub = left ^ bit
            while True:
                if minimum[sub | bit] is not None:
                    options.append(sub | bit)
                if not sub:
                    break
                sub = (sub - 1) & (left ^ bit)
        arcs[left] = (h, options)
    return core, free, minimum, arcs


def optimize(a, b, p, q, prepared, method, stats=None):
    core, free, minimum, arcs = prepared
    begin = clock()
    gains = [max(0, q * (b[i] - a[i]) - p) for i in free]
    offsets = [q * a[i] + g for i, g in zip(free, gains)]
    if method == "sweep":
        t1 = clock()
        cols = sweep([b[j] for j in core], [b[i] for i in free], offsets, q)
        cost = [
            {i: offsets[i] + q * max(0, b[j] - b[free[i]]) for i in cols} for j in core
        ]
    else:
        cost = [
            [off + q * max(0, b[j] - b[i]) for i, off in zip(free, offsets)]
            for j in core
        ]
        t1 = clock()
        cols = select(cost, method)
    t2 = clock()
    # Process smallest remaining row. Each layer permits the first t outsiders.
    # Solve for suffixes instead: skip the first available column, use it,
    # or take a bare block without consuming it.
    base = [None if x is None else -q * x for x in minimum]
    weight = [q * b[j] - p for j in core]
    scores = [0] * len(arcs)
    paths = [None] * len(arcs)
    for col in [None] + cols[::-1]:
        before, old = scores, paths
        scores = before.copy()
        paths = old.copy()
        for mask in range(1, len(arcs)):
            h, options = arcs[mask]
            w = weight[h]
            best = before[mask] if col is not None else None
            path = old[mask]
            assigned = w - cost[h][col] if col is not None else None
            for s in options:
                rest = mask ^ s
                bare = w + base[s]
                cand = bare + scores[rest]
                if best is None or cand > best:
                    best, path = cand, (s, None, paths[rest])
                if assigned is not None and assigned > bare:
                    cand = assigned + before[rest]
                    if cand > best:
                        best, path = cand, (s, col, old[rest])
            scores[mask], paths[mask] = best, path
    t3 = clock()
    path = paths[-1]
    groups = []
    used = set()
    while path:
        mask, col, path = path
        group = [i for k, i in enumerate(core) if mask >> k & 1]
        if col is not None:
            group.append(free[col])
            used.add(col)
        groups.append(group)
    for k, i in enumerate(free):
        if k in used:
            continue
        if gains[k]:
            groups.append([i])
        else:
            groups[0].append(i)
    part = tuple(map(tuple, groups))
    if q * value(a, b, part) - p * len(part) != scores[-1] + sum(gains):
        raise ArithmeticError("unattained value")
    if stats is not None:
        stats.update(
            matrix=t1 - begin,
            selection=t2 - t1,
            dp=t3 - t2,
            reconstruction=clock() - t3,
            retained=len(cols),
            r=len(core),
        )
    return part


def kernel(a, b, edges, p=0, q=1, method="monge", stats=None):
    check(a, b, edges, p, q)
    if not edges and stats is None:
        return linear(a, b, p, q)
    t = clock()
    data = prepare(a, b, edges)
    if stats is not None:
        stats["prep"] = clock() - t
    return optimize(a, b, p, q, data, method, stats)


def upper(a, b, edges, method="monge", lazy=True):
    check(a, b, edges, 0, 1)
    active = set() if lazy else set(edges)
    p, q = 0, 1
    while True:
        prepared = prepare(a, b, active) if active else None
        while True:
            part = (
                optimize(a, b, p, q, prepared, method)
                if prepared
                else linear(a, b, p, q)
            )
            v, k = value(a, b, part), len(part)
            if v * q == p * k:
                break
            p, q = v, k
        bad = violated(part, edges)
        if not bad:
            return Fraction(v, k), part
        active.add(bad[0])


def bounds(a, b, D, edges=frozenset(), method="monge", lazy=True):
    if type(D) != int or D <= 0:
        raise ValueError("normalization")
    hi, right = upper(a, b, edges, method, lazy)
    rev, left = upper(b, a, edges, method, lazy)
    return -rev / D, hi / D, left, right, True
