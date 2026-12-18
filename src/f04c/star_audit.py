"""Separate star-only check by guessing the earliest leaf-side detection."""

import csv
from fractions import Fraction as F
import re
import sys
from pathlib import Path
from heapq import nsmallest
from .bench import inputs


def maximum(a, b, neighbors, p, q):
    # Vertex zero is the hub. Every neighbor must be on the other side.
    vertices = range(1, len(a))
    limit = min(b[i] for i in neighbors)
    g = [max(0, q * (y - x) - p) for x, y in zip(a, b)]
    d = [q * x + y for x, y in zip(a, g)]
    best = None
    for beta in sorted({b[i] for i in vertices if b[i] <= limit}):
        forced = [0] + [i for i in vertices if b[i] < beta]
        x = min(a[i] for i in forced)
        y = min(b[i] for i in forced)
        rest = [i for i in vertices if b[i] >= beta]
        mass = sum(g[i] for i in rest)
        first = nsmallest(2, rest, key=b.__getitem__)
        cheap = nsmallest(2, rest, key=d.__getitem__)
        for i in [None] + [j for j in rest if j not in neighbors]:
            hub = (
                q * (y - x) - p if i is None else q * (min(y, b[i]) - min(x, a[i])) - p
            )
            other = (
                q * b[first[int(first[0] == i)]] + mass - d[cheap[int(cheap[0] == i)]]
            )
            v = hub + other - p - (g[i] if i is not None else 0)
            if best is None or v > best:
                best = v
    return best


def audit(path):
    with (path / "bench.csv").open() as f:
        data = {
            (r["cell"], r["case"], r["task"]): r["output"]
            for r in csv.DictReader(f)
            if r["algorithm"] == "cover" and r["cell"].startswith("star")
        }
    count = 0
    for cell, case, a, b, D, edges, z in inputs():
        if not cell.startswith("star"):
            continue
        neighbors = {v for _, v in edges}
        assert maximum(a, b, neighbors, 1, 3) == int(data[cell, case, "threshold"])
        l, h = [
            F(int(x), int(y)) * D
            for x, y in re.findall(
                r"Fraction\((-?\d+), (\d+)\)", data[cell, case, "interval"]
            )
        ]
        assert maximum(a, b, neighbors, h.numerator, h.denominator) == 0
        assert maximum(b, a, neighbors, -l.numerator, l.denominator) == 0
        count += 1
    assert count == 22
    print(count, "star thresholds and", 2 * count, "interval endpoints agree")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
