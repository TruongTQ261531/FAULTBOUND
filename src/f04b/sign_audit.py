"""Post-hoc verification of frozen final transcripts. No new queries or tuning."""

import csv
import gzip
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from .core import State, bounds, kernel, value, violated
from .data import B, development, external, table
from .policy import select
from .transplant import load


def possible(a, b, neg, limit=None):
    """Existence of a nonnegative advantage. None means the bound was insufficient."""
    if sum(b) >= sum(a):
        return True  # All singletons.
    cuts = set()
    core = {b.index(min(b))}
    while True:
        part = kernel(a, b, cuts, 0, 1)
        if value(a, b, part) < 0:
            return False
        bad = violated(part, neg)
        if not bad:
            return True
        # First-fit coloring refines a relaxed witness into a feasible one.
        # This need not preserve the score, so check its numerator again.
        blocked = {}
        for i, j in bad:
            blocked.setdefault(i, set()).add(j)
            blocked.setdefault(j, set()).add(i)
        refined = []
        for block in part:
            colors = []
            for i in block:
                for color in colors:
                    if color.isdisjoint(blocked.get(i, ())):
                        color.add(i)
                        break
                else:
                    colors.append({i})
            refined.extend(colors)
        assert not violated(refined, neg)
        if value(a, b, refined) >= 0:
            return True
        e = next((e for e in bad if limit is None or len(core.union(e)) <= limit), None)
        if e is None:
            return None
        cuts.add(e)
        core.update(e)


def audit(task):
    case, rec = task
    src, _, name, model, a, b, D, z, *_ = case
    pol = rec["policy"]
    s = State.new(len(a))
    path = []
    lo, hi = -1, 1
    for step in range(int(rec["queries"]) + 1):
        x, y = s.contract(a), s.contract(b)
        it = bounds(x, y, D, s.neg, 5 if len(a) <= 5 else 4)
        lo, hi = max(lo, it[0]), min(hi, it[1])
        assert lo <= 0 <= hi
        if step == int(rec["queries"]):
            assert round(float(lo), 10) == float(rec["lo"])
            assert round(float(hi), 10) == float(rec["hi"])
            break
        pair = select(s, x, y, it, pol, None)
        same = z[pair[0]] == z[pair[1]]
        path.append(f"{pair[0]}{'=' if same else '!'}{pair[1]}")
        s = s.step(pair, "SAME" if same else "DIFFERENT")
    assert sum("=" in step for step in path) == int(rec["same"])
    x, y = s.contract(a), s.contract(b)
    # Verify both directions without access to the true sign.
    p, q = possible(x, y, s.neg, 10), possible(y, x, s.neg, 10)
    assert p is not False or q is not False
    new = -1 if p is False else 1 if q is False else 0
    status = "missed" if new else "unresolved" if None in (p, q) else "insufficient"
    assert not new or (new == int(rec["sign"]) and not int(rec["exact"]))
    return dict(
        source=src,
        case=name,
        model=model,
        policy=pol,
        transcript=" ".join(path),
        status=status,
        new_winner=new,
        actual=int(rec["sign"]),
    )


def tasks(root):
    cases = (
        list(development())
        + list(external(root))
        + list(load(root / "Defects4J-multifault/multiple_faults"))
    )
    lookup = {(c[0], c[2], c[3]): c for c in cases}
    assert len(lookup) == len(cases)
    for file in ["runs.csv.gz", "transplant.csv.gz"]:
        with gzip.open(B / file, "rt") as f:
            for r in csv.DictReader(f):
                if (
                    r["regime"] == "clean"
                    and r["policy"] in ("adaptive", "leverage")
                    and r["budget"] == "10"
                    and r["abstain"] == "1"
                ):
                    yield lookup[r["source"], r["case"], r["model"]], r


if __name__ == "__main__":
    work = list(tasks(Path(sys.argv[1])))
    with ProcessPoolExecutor(4) as workers:
        table("sign_audit.csv", list(workers.map(audit, work, chunksize=4)))
