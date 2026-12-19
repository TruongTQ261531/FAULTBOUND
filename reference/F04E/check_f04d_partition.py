"""Independent finite check of the F04-D core to Max Weighted Partition reduction.
Python 3.10+, standard library only. Run python3 check_f04d_partition.py.
Checks exact optimum scores with inclusion-exclusion and brute force.
Does not measure performance, check witnesses or re-run the repository.
"""
from itertools import combinations
from collections import defaultdict, Counter
from random import Random
import json


def indices(mask):
    while mask:
        b = mask & -mask
        yield b.bit_length() - 1
        mask ^= b


def brute(adj, a, b, p, q):
    blocks = []
    def visit(i):
        if i == len(a):
            return sum(q*(min(b[j] for j in s)-min(a[j] for j in s))-p
                       for s in blocks)
        blocks.append([i])
        best = visit(i+1)
        blocks.pop()
        for s in blocks:
            if all(not (adj[i] >> j & 1) for j in s):
                s.append(i)
                best = max(best, visit(i+1))
                s.pop()
        return best
    return visit(0)


def labelled_partition(h, tables):
    # For each allowed universe Y, multiply slot polynomials in degree and score.
    # Inclusion-exclusion forces coverage. Degree h then forces disjointness.
    # Tables omit forbidden subsets. This small oracle uses explicit submasks
    # and sparse polynomials, without the accelerated transforms of Theorem 4.
    counts = Counter()
    for y in range(1 << h):
        product = {(0, 0): 1}
        for table in tables:
            choices = Counter((s.bit_count(), w) for s, w in table.items()
                              if s & ~y == 0)
            nxt = defaultdict(int)
            for (d, v), c in product.items():
                for (j, w), m in choices.items():
                    if d+j <= h:
                        nxt[d+j, v+w] += c*m
            product = nxt
        sign = (-1)**(h-y.bit_count())
        for (d, w), c in product.items():
            if d == h:
                counts[w] += sign*c
    assert all(c >= 0 for c in counts.values())
    return max(w for w, c in counts.items() if c)


def reduced(adj, a, b, p, q, cover):
    outside = sorted((i for i in range(len(a)) if not (cover >> i & 1)),
                     key=lambda i: (b[i], -adj[i].bit_count(), i))
    assert all(adj[i] & ~cover == 0 for i in outside)
    gain = [max(0, q*(y-x)-p) for x, y in zip(a, b)]
    anchors, rest = [], []
    for i in outside:
        if not gain[i] and not any(adj[i] & ~adj[j] == 0 for j in anchors):
            anchors.append(i)
        else:
            rest.append(i)
    core = list(indices(cover)) + anchors
    h = len(core)
    bare = {0: 0}
    slots = [{0: 0} for i in rest]
    for s in range(1, 1 << h):
        members = [core[j] for j in indices(s)]
        mask = sum(1 << j for j in members)
        if any(adj[j] & mask for j in members):
            continue
        x, y = min(a[j] for j in members), min(b[j] for j in members)
        bare[s] = q*(y-x)-p
        for i, col in zip(rest, slots):
            if not adj[i] & mask:
                col[s] = q*(min(y, b[i])-min(x, a[i]))-p-gain[i]
    return (sum(gain[i] for i in rest) + labelled_partition(h, slots+[bare]*h),
            h, len(rest))


def main():
    rng = Random(20261219)
    stats = Counter()
    for n in range(1, 6):
        pairs = list(combinations(range(n), 2))
        for code in range(1 << len(pairs)):
            adj = [0]*n
            for e in indices(code):
                u, v = pairs[e]
                adj[u] |= 1 << v
                adj[v] |= 1 << u
            cover = min((x for x in range(1 << n)
                         if all(x & (1 << i) or not adj[i] & ~x for i in range(n))),
                        key=int.bit_count)
            stats['graphs'] += 1
            ranks = list(range(1, n+1))
            a, b = rng.sample(ranks, n), rng.sample(ranks, n)
            tied = [[rng.randrange(4) for _ in ranks] for _ in range(2)]
            for x, y, p, q in [(a,b,0,1), (b,a,0,1), (a,b,3,2),
                               (b,a,-3,2), (*tied,1,3), ([0]*n,[1]*n,0,1)]:
                actual, h, r = reduced(adj,x,y,p,q,cover)
                wanted = brute(adj,x,y,p,q)
                stats['comparisons'] += 1
                stats['empty_core'] += int(h == 0)
                stats['outside_slots_present'] += int(r > 0)
                stats['zero_optimum'] += int(wanted == 0)
                stats['mismatches'] += int(actual != wanted)
                if actual != wanted:
                    raise RuntimeError((adj,x,y,p,q,cover,actual,wanted))
    print(json.dumps(stats, sort_keys=True))


if __name__ == '__main__':
    main()
