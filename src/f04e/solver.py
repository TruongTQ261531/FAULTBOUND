"""Exact signed partition verification on a supplied or greedy cover.

No floating point. Exponential in the promoted core. The OR transform is
pseudo-polynomial in the reduced loss budget. See F04E_THEORY.md.
"""

from dataclasses import dataclass
from fractions import Fraction
from math import gcd
from f04b.core import State, value, violated
from f04c.cover import greedy_cover
from f04c.solver import check
from f04d import solver as d


class Limit(Exception):
    """Resource guard. Never substitute an approximate result."""


def indices(s):
    while s:
        bit = s & -s
        yield bit.bit_length() - 1
        s ^= bit


def zeta(x, inverse=False):
    """In-place subset zeta / Möbius transform."""
    step = 1
    while step < len(x):
        for low in range(step, len(x), 2 * step):
            if inverse:
                for i in range(low, low + step):
                    x[i] -= x[i - step]
            else:
                for i in range(low, low + step):
                    x[i] += x[i - step]
        step *= 2


def packed(f, g, budget):
    """Minimum cost of unions, truncated at budget. Inputs use None for infinity."""
    h = len(f).bit_length() - 1
    digit = 2 * h + 1

    def encode(row):
        x = [0 if w is None or w > budget else 1 << (digit * w) for w in row]
        zeta(x)
        return x

    x = encode(f)
    y = x if f is g else encode(g)
    mask = (1 << (digit * (budget + 1))) - 1
    prod = [(a * b) & mask for a, b in zip(x, y)]
    zeta(prod, True)
    out = []
    for raw in prod:
        c = raw & mask
        out.append(((c & -c).bit_length() - 1) // digit if c else None)
    return out


def direct(f, g, budget):
    """Exact disjoint min-plus reference with the same loss budget."""
    ans = []
    for t in range(len(f)):
        best = None
        s = t
        while True:
            if f[s] is not None and g[t ^ s] is not None:
                v = f[s] + g[t ^ s]
                if v <= budget and (best is None or v < best):
                    best = v
            if not s:
                break
            s = (s - 1) & t
        ans.append(best)
    return ans


@dataclass
class Node:
    costs: list
    donor: int | None = None
    children: tuple = ()


def recover(node, t, core):
    """Find a disjoint minimizing split at each visited node, even for OR."""
    if not t:
        return
    if not node.children:
        yield [core[j] for j in indices(t)] + (
            [] if node.donor is None else [node.donor]
        )
        return
    a, b = node.children
    s = t
    while True:
        x, y = a.costs[s], b.costs[t ^ s]
        if x is not None and y is not None and x + y == node.costs[t]:
            yield from recover(a, s, core)
            yield from recover(b, t ^ s, core)
            return
        if s == 0:
            raise ArithmeticError("missing disjoint split")
        s = (s - 1) & t


def slots(a, b, p, q, edges, core, donors, gains, prune, local=False):
    blocks = d.independent(a, b, edges, p, q, core)
    bare = [None if w is None else w[2] for w in blocks]
    bare[0] = 0
    yield None, bare
    for i, ban in donors:
        if (
            local
            and prune
            and not any(
                q * (max(0, a[j] - a[i]) - max(0, b[j] - b[i])) > gains[i]
                for bit, j in enumerate(core)
                if not (ban >> bit & 1)
            )
        ):
            continue
        f = [None] * len(blocks)
        f[0] = 0
        useful = False
        for s, w in enumerate(blocks):
            if w is not None and not s & ban:
                x, y, z = w
                f[s] = q * (min(y, b[i]) - min(x, a[i])) - p - gains[i]
                useful |= f[s] > z
        # Never remove individual submasks. Deletion closure is essential.
        if useful or not prune:
            yield i, f


def small_masks(h):
    for i in range(h):
        yield 1 << i
        for j in range(i):
            yield (1 << i) | (1 << j)


def losses(tables, h, uniform, scale, local=False):
    bare = tables[0][1]
    lam = [bare[1 << i] for i in range(h)]
    for _, f in tables:
        masks = small_masks(h) if local else range(len(f))
        for s in masks:
            v = f[s]
            if v is not None:
                for i in indices(s):
                    lam[i] = max(lam[i], v - f[s ^ (1 << i)])
    if uniform:
        # Coarse cardinality charge. Sufficient on every feasible one-bit deletion.
        lam = [max(lam)] * h
    offset = [0] * (1 << h)
    for s in range(1, len(offset)):
        offset[s] = offset[s & (s - 1)] + lam[(s & -s).bit_length() - 1]
    cap = sum(lam[i] - bare[1 << i] for i in range(h))
    unit = 0 if scale else 1
    for _, f in tables:
        for s, v in enumerate(f):
            if v is not None:
                f[s] = w = offset[s] - v
                if w < 0:
                    raise ArithmeticError("negative loss")
                if w > cap:
                    f[s] = None
                elif unit != 1:
                    unit = gcd(unit, w)
    unit = unit or 1
    if unit > 1:
        for _, f in tables:
            for s, v in enumerate(f):
                if v is not None:
                    f[s] = v // unit
    return offset[-1], cap // unit, unit


def kernel(
    a,
    b,
    edges,
    p=0,
    q=1,
    cover=None,
    *,
    mode="packed",
    reduce=True,
    local=False,
    scale=True,
    max_bits=1_000_000,
    max_h=16,
    stats=None,
):
    """Use mode='auto' for D fallback on excessive digit width only."""
    edges = frozenset(edges)
    check(a, b, edges, p, q)
    if mode not in ("packed", "uniform", "direct", "auto"):
        raise ValueError("mode")
    x = list(greedy_cover(edges) if cover is None else cover)
    if any(type(i) != int for i in x):
        raise ValueError("invalid cover")
    core, types, dump, gains = d.promote(a, b, edges, p, q, x, "frontier")
    h = len(core)
    out = {} if stats is None else stats
    out.update(k=len(x), h=h, engine=mode)
    if max_h is not None and h > max_h:
        raise Limit("core")
    if not h:
        out.update(engine="empty", span=0, bits=0, slots=0)
        return tuple((i,) for i in range(len(a)))
    base = sum(gains[i] for group in types.values() for i in group)
    donors = d.retain(a, b, core, types, gains, q, "frontier" if reduce else "all")
    rows = list(slots(a, b, p, q, edges, core, donors, gains, reduce, local))
    offset, cap, unit = losses(rows, h, mode == "uniform", scale, local)
    bits = (2 * h + 1) * (cap + 1)
    out.update(span=cap, bits=bits, slots=h + len(rows) - 1, unit=unit)
    if mode != "direct" and max_bits is not None and bits > max_bits:
        if mode == "auto":
            out.update(engine="fallback-D")
            return d.kernel(a, b, edges, p, q, x)
        raise Limit("digits")
    combine = direct if mode == "direct" else packed
    out.update(engine=combine.__name__)

    def join(l, r):
        return Node(combine(l.costs, r.costs, cap), children=(l, r))

    # Padding identical optional bare slots to a power of two costs no optimum.
    root = Node(rows[0][1])
    for _ in range((h - 1).bit_length()):
        root = join(root, root)
    # Balance the optional donor tree for shallow reconstruction.
    layer = [root] + [Node(f, i) for i, f in rows[1:]]
    while len(layer) > 1:
        layer = [join(l, r) for l, r in zip(layer[::2], layer[1::2])] + (
            layer[-1:] if len(layer) % 2 else []
        )
    root = layer[0]
    if root.costs[-1] is None:
        raise ArithmeticError("singleton solution lost")
    optimum = base + offset - unit * root.costs[-1]
    part = list(recover(root, (1 << h) - 1, core))
    owner = {i: g for g in part for i in g}
    for group in types.values():
        for i in group:
            if i not in owner:
                if gains[i]:
                    part.append([i])
                else:
                    owner[dump[i]].append(i)
    part = tuple(map(tuple, part))
    if (
        sorted(i for g in part for i in g) != list(range(len(a)))
        or violated(part, edges)
        or q * value(a, b, part) - p * len(part) != optimum
    ):
        raise ArithmeticError("failed reconstruction")
    return part


def interval(a, b, D, edges=(), **options):
    if type(D) != int or D <= 0:
        raise ValueError("normalization")
    edges = frozenset(edges)
    if options.get("cover") is not None:
        options["cover"] = tuple(options["cover"])

    def upper(x, y):
        r = Fraction(0)
        for _ in range(len(a) + 2):
            w = kernel(x, y, edges, r.numerator, r.denominator, **options)
            v = Fraction(value(x, y, w), len(w))
            if v == r:
                return v / D, w
            r = v
        raise ArithmeticError("fractional iteration did not converge")

    hi, right = upper(a, b)
    lo, left = upper(b, a)
    return -lo, hi, left, right


def evidence(a, b, D, answers, **options):
    """Answers refer to original failure IDs. Supplied cover is on contracted IDs."""
    if len(a) != len(b):
        raise ValueError("alignment")
    state = State.new(len(a))
    for pair, answer in answers:
        if any(type(i) != int or not 0 <= i < len(a) for i in pair):
            raise ValueError("failure ID")
        state = state.step(pair, answer)
    lo, hi, l, r = interval(
        state.contract(a), state.contract(b), D, state.neg, **options
    )

    def expand(w):
        return tuple(tuple(i for j in g for i in state.groups[j]) for g in w)

    return lo, hi, expand(l), expand(r)
