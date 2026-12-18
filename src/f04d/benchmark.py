"""Paired exact solver study. Single worker, no simultaneous timing runs."""

from collections import defaultdict, Counter
from fractions import Fraction
from functools import partial
from itertools import combinations
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter_ns as clock
import csv, json, random, resource, signal, sys, tracemalloc
from f04b import core, policy
from f04c import solver as ordered, generic, cover
from . import solver


def exact_sets(a, b, e, p, q):
    # Complete set partitioning with canonical first vertex.
    blocks = solver.independent(a, b, e, p, q, list(range(len(a))))
    scores = [0] * len(blocks)
    trace = [0] * len(blocks)
    for m in range(1, len(scores)):
        bit = m & -m
        t = m ^ bit
        best = None
        while True:
            s = bit | t
            if blocks[s]:
                v = scores[m ^ s] + blocks[s][2]
                if best is None or v > best:
                    best, trace[m] = v, s
            if t == 0:
                break
            t = (t - 1) & (m ^ bit)
        scores[m] = best
    part = []
    m = len(blocks) - 1
    while m:
        s = trace[m]
        part.append(tuple(i for i in range(len(a)) if s >> i & 1))
        m ^= s
    return tuple(part)


def samples():
    for n, k, kind, mult, cost in [
        (8, 2, "path", 2, "unit"),
        (10, 3, "path", 2, "unit"),
        (10, 3, "path", 6, "skew"),
        (10, 3, "dense", 2, "unit"),
        (12, 2, "dense", 4, "skew"),
        (32, 1, "dense", 4, "skew"),
        (64, 2, "dense", 4, "skew"),
        (64, 3, "dense", 4, "skew"),
        (64, 4, "dense", 4, "skew"),
        (64, 4, "private", 4, "skew"),
        (64, 4, "random", 4, "skew"),
        (256, 3, "dense", 4, "skew"),
        (256, 3, "private", 4, "skew"),
        (256, 3, "dense", 1, "unit"),
    ]:
        name = f"{kind}-{n}-{k}-{mult}-{cost}"
        for trial in range(9):
            rng = random.Random(f"40404|{name}|{trial}")
            if kind == "path":
                seq = [u for i in range(k) for u in (k + i, i)] + [2 * k]
                edges = {tuple(sorted((i, j))) for i, j in zip(seq, seq[1:])}
            else:
                edges = {(i, k + i) for i in range(k)}
                for j in range(k, n):
                    if kind == "private":
                        edges.add(((j - k) % k, j))
                    if kind == "dense":
                        edges.update((i, j) for i in range(k))
                    if kind == "random":
                        edges.update((i, j) for i in range(k) if rng.random() < 0.45)
            ids = list(range(n * mult))
            durations = {
                i: 1 if cost == "unit" else 2 ** rng.randrange(13) for i in ids
            }
            rng.shuffle(ids)
            a, D = core.midpoint(ids, durations, range(n))
            rng.shuffle(ids)
            b, _ = core.midpoint(ids, durations, range(n))
            yield name, str(trial), a, b, D, edges, (), mult, cost
    panel = json.loads(Path("results/F04_C/join.json").read_bytes())
    for r in [v for v in panel if v["status"] == "eligible" and 5 <= v["failed"] <= 10][
        :18
    ]:
        z = r["z"]
        e = {(i, j) for i, j in combinations(range(len(z)), 2) if z[i] != z[j]}
        yield "timed", r["path"], r["a"], r["b"], r["D"], set(sorted(e)[:3]), z, r[
            "n"
        ] / len(z), "observed"


class Limit(Exception):
    pass


def method(name, a, b, e, p, q, stats=None):
    if name in ("ODP", "partition"):
        from .coalitions import odp

        if len(a) > 12:
            raise Limit("n")
        return (odp if name == "ODP" else exact_sets)(a, b, e, p, q)
    if name == "CP":
        if len(a) > 32:
            raise Limit("n")
        return generic.kernel(a, b, e, p, q, seconds=0.35)
    if name in ("B", "untrimmed", "monge", "sweep"):
        if len({b.index(min(b))} | {v for edge in e for v in edge}) > 11:
            raise Limit("endpoints")
        if name in ("B", "untrimmed"):
            return core.kernel(a, b, e, p, q, trim=name == "B")
        return ordered.kernel(a, b, e, p, q, name, stats if e else None)
    x = cover.greedy_cover(e)
    if name == "cover":
        if len(x) > 5:
            raise Limit("cover")
        return cover.kernel(a, b, e, p, q, x)
    if name in ("types", "frontier"):
        if len(solver.promote(a, b, e, p, q, x, name)[0]) > 11:
            raise Limit("anchors")
        return solver.kernel(a, b, e, p, q, x, name, stats)
    raise ValueError(name)


def bounds(name, a, b, D, e):
    if name not in ("B", "untrimmed", "monge", "sweep"):
        return solver.interval(a, b, D, e, partial(method, name))

    # Same lazy violations as the archived solvers, with an explicit cap.
    def upper(x, y):
        cuts = set()
        p, q = 0, 1
        while True:
            if len({y.index(min(y))} | {v for edge in cuts for v in edge}) > 11:
                raise Limit("endpoints")
            data = (
                ordered.prepare(x, y, cuts)
                if cuts and name in ("monge", "sweep")
                else None
            )
            while True:
                part = (
                    ordered.optimize(x, y, p, q, data, name)
                    if data
                    else core.kernel(x, y, cuts, p, q, trim=name != "untrimmed")
                )
                v, k = core.value(x, y, part), len(part)
                if v * q == p * k:
                    break
                p, q = v, k
            bad = core.violated(part, e)
            if not bad:
                return Fraction(v, k * D), part
            cuts.add(bad[0])

    hi, right = upper(a, b)
    low, left = upper(b, a)
    return -low, hi, left, right, True


def session(name, a, b, D, z):
    s = core.State.new(len(z))
    steps = []
    for h in range(4):
        x, y = s.contract(a), s.contract(b)
        w = bounds(name, x, y, D, s.neg)
        steps.append(w[:2])
        if h == 3 or core.winner(*w[:2]) or w[0] == w[1]:
            break
        pair = policy.select(s, x, y, w, "leverage", None)
        if pair is None:
            break
        steps.append(pair)
        s = s.step(pair, "SAME" if z[pair[0]] == z[pair[1]] else "DIFFERENT")
    return steps


def write(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=list(dict.fromkeys(k for r in rows for k in r)),
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(rows)


def summarize(rows):
    keys = ("family", "task", "method")
    by = defaultdict(list)
    times = {}
    for r in rows:
        by[tuple(r[k] for k in keys)].append(r)
        if r["status"] == "exact":
            times[r["family"], r["case"], r["task"], r["method"]] = r["ns"]
    summary = []
    for key, vals in sorted(by.items()):
        good = [r for r in vals if r["status"] == "exact"]
        row = dict(
            zip(keys, key),
            total=len(vals),
            exact=len(good),
            timeout=sum(r["status"] == "timeout" for r in vals),
        )
        for metric in (
            "ns",
            "prep",
            "selection",
            "dp",
            "rebuild",
            "peak",
            "h",
            "retained",
        ):
            grp = sorted(r[metric] for r in good if metric in r)
            if grp:
                row[metric + "_median"] = median(grp)
                row[metric + "_p95"] = grp[ceil(0.95 * len(grp)) - 1]
        for base in ["cover", "B", "sweep", "partition", "types"]:
            ratios = [
                times[r["family"], r["case"], r["task"], base] / r["ns"]
                for r in good
                if (r["family"], r["case"], r["task"], base) in times
            ]
            if ratios:
                row[base + "_over_method"] = round(median(ratios), 4)
        summary.append(row)
    return summary


def alarm(*args):
    raise TimeoutError()


def supplement():
    from .utility import cases

    for row in samples():
        if len(row[2]) <= 12:
            yield row
    for panel, project, case, strict, timing, coords in cases():
        if timing or not panel.startswith("held-"):
            continue
        a, b, D, z = coords
        edges = [(i, j) for i, j in combinations(range(len(z)), 2) if z[i] != z[j]]
        yield panel, case, a, b, D, set(edges[:3]), z, None, "observed"


def main(out, extra=False):
    out.mkdir(parents=True, exist_ok=True)
    signal.signal(signal.SIGALRM, alarm)
    rng = random.Random(40404)
    rows = []
    memory = set()
    for family, case, a, b, D, e, z, mult, cost in supplement() if extra else samples():
        if case == "0":
            print(family, flush=True)
        for task in (
            ["threshold", "interval", "session"] if z else ["threshold", "interval"]
        ):
            names = [
                "B",
                "untrimmed",
                "monge",
                "sweep",
                "cover",
                "CP",
                "partition",
                "frontier",
                "types",
            ]
            if extra:
                names.append("ODP")
            rng.shuffle(names)
            expected = None
            for name in names:

                def invoke(stats):
                    if task == "threshold":
                        return method(name, a, b, e, 1, 3, stats)
                    if task == "interval":
                        return bounds(name, a, b, D, e)
                    return session(name, a, b, D, z)

                r = dict(
                    family=family,
                    case=case,
                    task=task,
                    method=name,
                    n=len(a),
                    edges=len(e),
                    density=1 / mult if mult else "",
                    cost=cost,
                    cover_size=len(cover.greedy_cover(e)),
                )
                rows.append(r)
                start = clock()
                try:
                    signal.setitimer(signal.ITIMER_REAL, 1.2)
                    ans = invoke(r)
                    r["ns"] = clock() - start
                except (TimeoutError, Limit) as exc:
                    r.update(
                        status="timeout" if isinstance(exc, TimeoutError) else str(exc),
                        ns=clock() - start,
                    )
                    continue
                finally:
                    signal.setitimer(signal.ITIMER_REAL, 0)
                if task == "threshold":
                    assert sorted(sum(ans, ())) == list(
                        range(len(a))
                    ) and not core.violated(ans, e)
                    result = 3 * core.value(a, b, ans) - len(ans)
                elif task == "interval":
                    for part, v in zip(ans[2:4], ans[:2]):
                        assert sorted(sum(part, ())) == list(
                            range(len(a))
                        ) and not core.violated(part, e)
                        assert Fraction(core.value(a, b, part), D * len(part)) == v
                    result = ans[:2]
                else:
                    result = ans
                if expected is None:
                    expected = result
                assert expected == result, (r, result, expected)
                r.update(output=str(result), status="exact")
                if (family, task, name) not in memory:
                    memory.add((family, task, name))
                    tracemalloc.start()
                    try:
                        signal.setitimer(signal.ITIMER_REAL, 4)
                        invoke({})
                        r["peak"] = tracemalloc.get_traced_memory()[1]
                    except (TimeoutError, Limit):
                        r["mem_limit"] = 1
                    finally:
                        signal.setitimer(signal.ITIMER_REAL, 0)
                        tracemalloc.stop()
            assert expected is not None
        write(out / "benchmark.csv", rows)
    write(out / "bench_summary.csv", summarize(rows))
    print(
        Counter(r["status"] for r in rows),
        "maxrss KiB",
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--supplement" in sys.argv)
