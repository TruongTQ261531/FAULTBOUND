"""Explicit 3-CNF -> vertex-cover coloring -> paired TCP construction."""

from itertools import combinations, product
from math import ceil


def graph(n, clauses, width=None):
    if n < 1:
        raise ValueError("empty variable set")
    l = width if width is not None else max(1, (n.bit_length() - 1) // 2)
    d = 1 << l
    chunks = ceil(n / l)
    palette = 3 * d
    core = palette + 3 * chunks
    size = core
    edges = set(combinations(range(palette), 2))

    def pin(pos, v):
        return pos * d + v

    def variable(pos, group):
        return palette + pos * chunks + group

    def forbid(groups, values):
        nonlocal size
        allowed = {pin(pos, v) for pos, v in enumerate(values)}
        edges.update((i, size) for i in range(palette) if i not in allowed)
        edges.update((variable(pos, g), size) for pos, g in enumerate(groups))
        size += 1

    for g in range(chunks):
        for pos in range(3):
            edges.update((i, variable(pos, g)) for i in range(palette) if i // d != pos)
        for p in (1, 2):
            for a, b in product(range(d), repeat=2):
                if a == b:
                    continue
                if p == 1:
                    forbid([g, g], [a, b])
                else:
                    # Only slots 0 and 2 participate in this disequality test.
                    edges.update(
                        (i, size)
                        for i in range(palette)
                        if i not in (pin(0, a), pin(2, b))
                    )
                    edges.add((variable(0, g), size))
                    edges.add((variable(2, g), size))
                    size += 1
    for clause in clauses:
        if not 1 <= len(clause) <= 3 or not all(1 <= abs(x) <= n for x in clause):
            raise ValueError("invalid nonempty clause")
        coords = [divmod(abs(x) - 1, l) for x in clause]
        choices = [
            [v for v in range(d) if (v >> bit) & 1 == int(x < 0)]
            for x, (_, bit) in zip(clause, coords)
        ]
        for vals in product(*choices):
            forbid([g for g, _ in coords], vals)
    return size, edges, core, palette


def schedules(size, edges, t):
    """A has one leading pass. B postpones the universal failure by t."""
    tests = list(range(size))
    separator = size
    passes = list(range(size + 1, size + t + 2))
    A = [passes[0], *tests, separator, *passes[1:]]
    B = [*tests, *passes, separator]
    assert sorted(A) == sorted(B) == list(range(len(A)))

    def ranks(order):
        ranks = [0] * (size + 1)
        for h, i in enumerate(order, 1):
            if i <= size:
                ranks[i] = h
        return ranks

    return ranks(A), ranks(B), len(A), edges | {(v, separator) for v in tests}
