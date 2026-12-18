"""Retrospective minimum evidence by separation, bounded to three answers."""

from itertools import combinations
import sys, json
from pathlib import Path
from f04b import core, tree
from .solver import kernel
from .utility import cases, sign


def minimum(a, b, D, z, limit=3):
    n = len(z)
    pairs = list(combinations(range(n), 2))
    excluded = [0] * len(pairs)
    target = 0
    worlds = []
    truth = sign(tree.score(a, b, z))
    assert truth
    # A nonnegative witness in this orientation refutes a strict certificate.
    if truth > 0:
        a, b = b, a
    for budget in range(limit + 1):
        for candidate in combinations(range(len(pairs)), budget):
            hit = 0
            for p in candidate:
                hit |= excluded[p]
            if hit != target:
                continue
            s = core.State.new(n)
            for p in candidate:
                i, j = pairs[p]
                s = s.step((i, j), "SAME" if z[i] == z[j] else "DIFFERENT")
            x, y = s.contract(a), s.contract(b)
            part = kernel(x, y, s.neg)
            if core.value(x, y, part) < 0:
                assert len(candidate) == budget
                return [pairs[p] for p in candidate], worlds
            ids = core.labels(part)
            f = {v: ids[i] for i, g in enumerate(s.groups) for v in g}
            w = [f[v] for v in range(n)]
            assert tree.score(a, b, w) >= 0
            bit = target + 1
            for p, (i, j) in enumerate(pairs):
                if (z[i] == z[j]) != (w[i] == w[j]):
                    assert p not in candidate
                    excluded[p] |= bit
            target |= bit
            worlds.append(w)
    return None, worlds


def main(path):
    result = []
    for panel, project, name, strict, timing, coords in cases():
        if timing or not panel.startswith("held-"):
            continue
        answers, worlds = minimum(*coords)
        print(name, answers, len(worlds), flush=True)
        result.append(
            dict(panel=panel, case=name, answers=answers, counterworlds=worlds)
        )
    path.write_text(json.dumps(result, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
