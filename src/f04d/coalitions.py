"""Two distinguished agents and ordered splits, adapted from Rahwan et al.'s ODP."""

from .solver import independent


def odp(a, b, e, p, q):
    n = len(a)
    if n == 1:
        return ((0,),)
    blocks = independent(a, b, e, p, q, list(range(n)))
    weights = [v[2] if v else None for v in blocks]
    # The two low bits label the distinguished agents. Other masks shifted by two.
    full = (1 << (n - 2)) - 1
    f = [None] * (full + 1)
    trace = [None] * (full + 1)
    for m in range(full + 1):
        all_bits = (m << 2) | 3
        f[m] = weights[all_bits]
        trace[m] = (all_bits,)
        outside = full ^ m
        allowed = ((outside & -outside) - 1) if outside else full
        s = m
        while True:
            x = s << 2
            rest = m ^ s
            y = rest << 2
            u, v = weights[x | 1], weights[y | 2]
            if u is not None and v is not None:
                score = u + v
                if f[m] is None or score > f[m]:
                    f[m] = score
                    trace[m] = (x | 1, y | 2)
            if not s:
                break
            # A block without either distinguished agent is peeled in order
            # of decreasing least member. Some residual masks are infeasible.
            if s & allowed and weights[x] is not None and f[rest] is not None:
                score = weights[x] + f[rest]
                if f[m] is None or score > f[m]:
                    f[m] = score
                    trace[m] = (x, *trace[rest])
            s = (s - 1) & m
    return tuple(tuple(i for i in range(n) if s >> i & 1) for s in trace[full])
