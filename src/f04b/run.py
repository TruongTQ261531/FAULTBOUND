"""Offline budget replay. Use python -m f04b.run INPUT_ROOT from repository root."""

from .data import B, external, development, table, digest
from .policy import BASE, ABL, SMALL, select
from .core import bounds, State, winner
from .tree import Tree
from fractions import Fraction as F
from pathlib import Path
import random, sys, time, collections, functools, resource, csv, gzip, io, concurrent.futures


def run(case):
    src, group, name, model, a, b, D, z, mat, n = case
    m = len(a)
    sets = collections.defaultdict(list)
    for i, t in enumerate(z):
        sets[t].append(i)
    truth = F(
        sum(min(b[j] for j in g) - min(a[j] for j in g) for g in sets.values()),
        D * len(sets),
    )
    sign = (truth > 0) - (truth < 0)
    initial = State.new(m)
    agree = (min(b) - min(a)) * (sum(b) - sum(a)) > 0
    tree = Tree(a, b) if m <= 5 else None

    @functools.lru_cache(None)
    def verify(groups, neg):
        s = State(groups, neg)
        x, y = s.contract(a), s.contract(b)
        return x, y, bounds(x, y, D, neg, cap=5 if m <= 5 else 4)

    start = verify(initial.groups, initial.neg)
    seed = "40427|" + name + "|" + model
    out = []
    stats = []
    attempts = [(p, "clean") for p in BASE + ABL + (SMALL if tree else ())]
    if model != "constructed" and not src.endswith("first"):
        attempts.extend(
            (p, r)
            for r in ["missing", "noise"]
            for p in ("adaptive", "uniform", "anchor")
        )
    for pol, regime in attempts:
        clock = time.perf_counter_ns()
        rng = random.Random(seed + "|pair")
        s = initial
        static = initial
        mask = tree.all if tree else 0
        same = diff = unknown = 0
        lo, hi = start[2][:2]
        done = False
        path = []
        for budget in range(11):
            if not done:
                x, y, interval = verify(
                    s.groups, frozenset() if pol == "positive" else s.neg
                )
                l, h, _, _, exact = interval
                lo = max(lo, l)
                hi = min(hi, h)
                assert lo <= hi
                pred = winner(lo, hi)
                if regime != "noise":
                    assert lo <= truth <= hi and pred in (0, sign)
                safe = (
                    int((lo > F(-1, 50) if min(b) > min(a) else hi < F(1, 50)))
                    if agree
                    else ""
                )
                row = (
                    pred,
                    int(pred != 0 and sign == pred),
                    int(pred != 0 and sign != pred),
                    int(pred == 0),
                    same + diff + unknown,
                    same,
                    diff,
                    unknown,
                    round(float(lo), 10),
                    round(float(hi), 10),
                    round(float(hi - lo), 10),
                    round(float(max(0, min(-lo, hi))), 10),
                    int(exact),
                    safe,
                )
                done = pred != 0 or lo == hi
            out.append(
                (
                    src,
                    group,
                    name,
                    model,
                    m,
                    n,
                    len(sets),
                    mat,
                    round(float(truth), 10),
                    sign,
                    regime,
                    pol,
                    budget,
                    *row,
                )
            )
            if done or budget == 10:
                continue
            if pol in SMALL:
                pair = tree.pick(mask, pol)
            elif pol == "static":
                while True:
                    pair = select(static, *start, "adaptive", rng)
                    if pair is None:
                        break
                    static = static.step(pair, "UNKNOWN")
                    ids = {v: i for i, g in enumerate(s.groups) for v in g}
                    p, q = pair
                    if s.query(ids[p], ids[q]) is not None:
                        break
            else:
                pair = select(s, x, y, interval, pol, rng)
            if pair is None:
                done = True
                continue
            p, q = pair
            assert pair not in path
            path.append(pair)
            hit = z[p] == z[q]
            coin = int(digest(seed + str(pair))[:12], 16) / 2**48
            if regime == "missing" and coin < 0.25:
                unknown += 1
                s = s.step(pair, "UNKNOWN")
                continue
            if regime == "noise" and coin < 0.10:
                hit = not hit
            same += int(hit)
            diff += int(not hit)
            s = s.step(pair, "SAME" if hit else "DIFFERENT")
            if pol in SMALL:
                cut = tree.masks[pair]
                mask = mask & cut if hit else mask & ~cut
        stats.append((src, pol, regime, time.perf_counter_ns() - clock))
    costs = None
    if tree:
        worst, wp = tree.solve(tree.all, "worst")
        total, ep = tree.solve(tree.all, "expected")
        costs = (
            name,
            model,
            m,
            len(tree.z),
            worst,
            str(wp),
            total / len(tree.z),
            str(ep),
        )
    verify.cache_clear()
    if tree:
        tree.solve.cache_clear()
        tree.width.cache_clear()
    return out, stats, costs, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


FIELDS = "source cluster case model m n faults material truth sign regime policy budget decision correct false abstain queries same different unknown lo hi width regret exact safe002".split()
if __name__ == "__main__":
    assert __debug__
    start = time.monotonic()
    cases = list(development()) + list(external(Path(sys.argv[1])))
    times = collections.defaultdict(list)
    peak = 0
    records = 0
    trees = []
    with (
        concurrent.futures.ProcessPoolExecutor(4) as ex,
        gzip.GzipFile(str(B / "runs.csv.gz"), "wb", mtime=0, compresslevel=6) as file,
        io.TextIOWrapper(file, encoding="utf8", newline="") as stream,
    ):
        w = csv.writer(stream)
        w.writerow(FIELDS)
        for i, (rows, stats, cost, mem) in enumerate(
            ex.map(run, cases, chunksize=3), 1
        ):
            peak = max(peak, mem)
            w.writerows(rows)
            records += len(rows)
            for src, pol, reg, t in stats:
                times[pol, reg].append(t)
            if cost:
                trees.append(
                    dict(
                        zip(
                            "case model m worlds optimal_worst first_worst optimal_mean first_mean".split(),
                            cost,
                        )
                    )
                )
            if i % 100 == 0:
                print(i, round(time.monotonic() - start, 2), peak, flush=True)
    table("tree.csv", trees)
    table(
        "timing.csv",
        [
            dict(
                policy=k,
                regime=r,
                trajectories=len(v),
                cpu_wall_ms=sum(v) / 1e6,
                median_us=sorted(v)[len(v) // 2] / 1e3,
                p95_us=sorted(v)[int(0.95 * len(v))] / 1e3,
            )
            for (k, r), v in times.items()
        ],
    )
    print(
        "cases, rows, seconds, peak_worker_KiB, parent_KiB",
        len(cases),
        records,
        time.monotonic() - start,
        peak,
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
