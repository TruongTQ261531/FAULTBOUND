"""Finite checks of the supplied paper formulas and explicit repairs."""

import json
from itertools import combinations, permutations, product
from random import Random


def requirement(k):
    # Only pairs in distinct rows and distinct columns can affect the original problem.
    rows = list(combinations(range(k), 2))
    ids = {
        (i, j, x, y): m
        for m, ((i, j), (x, y)) in enumerate(product(rows, permutations(range(k), 2)))
    }
    original = []
    symmetric = []
    for z in permutations(range(k)):
        used = sum(1 << ids[i, j, z[i], z[j]] for i, j in rows)
        swapped = sum(1 << ids[i, j, z[j], z[i]] for i, j in rows)
        original.append(used)
        symmetric.append(used | swapped)
    # The split palettes force two agreeing copies, then only the ordered tuple.
    fixed = []
    for l, r in product(permutations(range(k)), repeat=2):
        if any(l[i] != r[i] for i in range(k)):
            continue
        fixed.append(sum(1 << ids[i, j, l[i], r[j]] for i, j in rows))
    false_neg = false_pos = repaired = 0
    for mask in range(1 << len(ids)):

        def accepts(req):
            return any(not need & ~mask for need in req)

        ground = accepts(original)
        false_neg += int(ground and not accepts(symmetric))
        false_pos += int(not ground and accepts(symmetric))
        repaired += int(ground != accepts(fixed))
    assert repaired == 0 and false_pos == 0 and false_neg
    return dict(
        k=k,
        graphs=1 << len(ids),
        printed_false_neg=false_neg,
        printed_false_pos=false_pos,
        repaired_mismatch=repaired,
    )


def explicit(k, present, repair):
    # Build actual graph; precoloring a palette clique is WLOG.
    size = k * (2 if repair else 1)
    graph = []

    def vertex(neighbors):
        j = len(graph)
        graph.append(set(neighbors))
        for i in graph[j]:
            graph[i].add(j)
        return j

    for i in range(size):
        vertex(range(i))
    X = []
    for shift in range(0, size, k):
        copy = []
        for i in range(k):
            copy.append(
                vertex(set(copy) | (set(range(size)) - set(range(shift, shift + k))))
            )
        X.append(copy)
    cover = len(graph)

    def forbid(i, j, x, y):
        vertex((set(range(size)) - {x, y + size - k}) | {X[0][i], X[-1][j]})

    for i, j in combinations(range(k), 2):
        for x, y in permutations(range(k), 2):
            if (i, j, x, y) not in present:
                forbid(i, j, x, y)
    if repair:
        for i in range(k):
            for x, y in permutations(range(k), 2):
                forbid(i, i, x, y)
    assert all(j < cover for adj in graph[cover:] for j in adj)

    def search(z):
        i = len(z)
        if i == cover:
            return all(len({z[j] for j in nbr}) < size for nbr in graph[cover:])
        return any(
            search(z + [c])
            for c in set(range(size)) - {z[j] for j in graph[i] if j < i}
        )

    return search(list(range(size)))


def slots():
    def best(h, fs):
        return max(
            sum(
                f[sum(1 << i for i in range(h) if assignment[i] == j)]
                for j, f in enumerate(fs)
            )
            for assignment in product(range(len(fs)), repeat=h)
        )

    def restrict(fs, i, c):
        # Eliminate highest remaining bit i and fix ownership to c.
        return [
            [f[s | ((j == c) << i)] for s in range(1 << i)] for j, f in enumerate(fs)
        ]

    rng = Random(40405)
    for _ in range(200):
        n = rng.randint(1, 4)
        fs = [
            [rng.randint(-9, 9) for _ in range(1 << n)]
            for _ in range(rng.randint(1, 5))
        ]
        w = best(n, fs)
        for i in reversed(range(n)):
            fs = next(
                r for j in range(len(fs)) if best(i, r := restrict(fs, i, j)) == w
            )
        assert sum(f[0] for f in fs) == w
    assert best(1, [[0, 1]]) == 1 and best(0, [[0]]) == 0
    return 200


if __name__ == "__main__":
    rng = Random(40405)
    k = 2
    diag = {(0, 1, 0, 1)}
    assert not explicit(k, diag, False) and explicit(k, diag, True)
    for k in (2, 3, 4):
        for _ in range(40):
            edges = {
                (i, j, x, y)
                for i, j in combinations(range(k), 2)
                for x, y in permutations(range(k), 2)
                if rng.randrange(2)
            }

            def ok(z, swap):
                return all(
                    (i, j, z[j] if swap else z[i], z[i] if swap else z[j]) in edges
                    for i, j in combinations(range(k), 2)
                )

            for fixed in (False, True):
                assert explicit(k, edges, fixed) == any(
                    ok(z, False) and (fixed or ok(z, True))
                    for z in permutations(range(k))
                )
    print(
        json.dumps(
            dict(
                normalized=[requirement(2), requirement(3)],
                explicit_graph_checks=242,
                corrected_self_reductions=slots(),
            ),
            indent=2,
        )
    )
