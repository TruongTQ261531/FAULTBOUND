"""Exact row-saturating Hungarian and sorted Monge assignment."""

from heapq import nsmallest


def hungarian(cost):
    """Return column by row. None denotes an absent edge, -1 an unmatched row."""
    if not cost:
        return []
    r, m = len(cost), len(cost[0])
    if any(len(row) != m for row in cost):
        raise ValueError("ragged matrix")
    bound = max((abs(x) for row in cost for x in row if x is not None), default=0)
    dummy = 2 * r * bound + 1
    matrix = [
        [0] + [dummy + 1 if x is None else x for x in row] + [dummy] * r for row in cost
    ]
    size = m + r + 1
    u, v = [0] * (r + 1), [0] * size
    owner, prev = [0] * size, [0] * size
    for k in range(1, r + 1):
        owner[0] = k
        j = 0
        dist = [None] * size
        done = [False] * size
        while owner[j]:
            done[j] = True
            row = owner[j]
            delta = None
            for h in range(1, size):
                if done[h]:
                    continue
                d = matrix[row - 1][h] - u[row] - v[h]
                if dist[h] is None or dist[h] > d:
                    dist[h], prev[h] = d, j
                if delta is None or delta > dist[h]:
                    delta, nxt = dist[h], h
            for h in range(size):
                if done[h]:
                    u[owner[h]] += delta
                    v[h] -= delta
                else:
                    dist[h] -= delta
            j = nxt
        while j:
            owner[j] = owner[prev[j]]
            j = prev[j]
    ans = [-1] * r
    for h in range(1, m + 1):
        if owner[h]:
            ans[owner[h] - 1] = h - 1
    return ans


def ordered(cost):
    """Rows and columns in Monge order, m >= r. Return selected indices."""
    r = len(cost)
    if not r:
        return []
    m = len(cost[0])
    if m < r:
        raise ValueError("not enough columns")
    # D[h,j] ends row h at column j+h or earlier, j counts allowed skips.
    prev = [0] * (m - r + 1)
    trace = []
    for h, row in enumerate(cost):
        take = bytearray(len(prev))
        now = []
        for j, v in enumerate(prev):
            alt = v + row[h + j]
            if j == 0 or alt < now[-1]:
                take[j] = 1
                now.append(alt)
            else:
                now.append(now[-1])
        trace.append(take)
        prev = now
    cols = []
    j = m - r
    for h in reversed(range(r)):
        while not trace[h][j]:
            j -= 1
        cols.append(h + j)
    return cols[::-1]


def select(cost, method):
    r, m = len(cost), len(cost[0])
    if method == "all" or m <= r:
        return list(range(m))
    if method == "monge":
        return ordered(cost)
    if method == "hungarian":
        return sorted(hungarian(cost))
    if method in ("heap", "sort"):
        pool = set()
        for row in cost:
            if method == "heap":
                pool.update(nsmallest(r, range(m), key=row.__getitem__))
            else:
                pool.update(sorted(range(m), key=row.__getitem__)[:r])
        return sorted(pool)
    raise ValueError(method)


def sweep(rows, columns, offsets, q):
    """Sorted b coordinates. Marginal costs after sweep, no dense matrix."""
    from heapq import heappop, heappush, heapreplace

    r, m = len(rows), len(columns)
    if m <= r:
        return list(range(m))
    h = i = 0
    paid = []  # largest of first h differences, negated
    waiting = []  # later differences, stored net of q * current coordinate
    while h < r or i < m:
        if h < r and (i == m or rows[h] <= columns[i]):
            if waiting:
                d, j = heappop(waiting)
                heappush(paid, (-d - q * rows[h], -j))
            h += 1
        else:
            x = columns[i]
            d, j = offsets[i], i
            if len(paid) < h:
                heappush(paid, (-d, -j))
            else:
                if h and (-d, -j) > paid[0]:
                    old, k = heapreplace(paid, (-d, -j))
                    d, j = -old, -k
                heappush(waiting, (d - q * x, j))
            i += 1
    return sorted(-j for _, j in paid)
