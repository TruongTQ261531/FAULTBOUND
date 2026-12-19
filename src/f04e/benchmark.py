"""Matched experiments on complete schedules. No collection or policy changes."""

import csv, gzip, json, random, signal, sys, tracemalloc, resource
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict, Counter
from statistics import median
from time import perf_counter_ns as clock
from f04b import core
from f04c import cover
from f04d import solver as d
from . import solver as e

ROOT = Path("results/F04_D")
MODES = ("B", "C", "D", "E", "direct", "uniform", "all", "full", "auto")


def write(file, rows):
    with file.open("w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=list(dict.fromkeys(k for r in rows for k in r)),
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(rows)


def synthetic():
    for family, n, k, scheme in [
        ("path", 8, 2, "rank"),
        ("path", 10, 3, "rank"),
        ("dense", 10, 2, "rank"),
        ("private", 16, 3, "rank"),
        ("dense", 48, 3, "rank"),
        ("private", 48, 3, "rank"),
        ("private", 16, 3, "small"),
        ("private", 16, 3, "prefix"),
        ("private", 16, 3, "binary"),
        ("private", 16, 3, "scaled"),
        ("private", 16, 3, "ties"),
    ]:
        for r in range(7):
            # Aligned rank/small/prefix/scaled/binary schedules within a graph family.
            rand = random.Random(f"40405|{family}|{n}|{k}|{r}")
            if family == "path":
                seq = [v for i in range(k) for v in (k + i, i)] + [2 * k]
                edges = {tuple(sorted(p)) for p in zip(seq, seq[1:])}
            else:
                edges = {
                    (i, j)
                    for i in range(k)
                    for j in range(k, n)
                    if family == "dense" or i == j % k
                }
            N = 2 * n
            order = [list(range(N - 1)) for _ in range(2)]
            for seq in order:
                rand.shuffle(seq)
                seq.insert(0, N - 1)
            if scheme == "rank":
                a, b = [[o.index(i) + 1 for i in range(n)] for o in order]
                D = N
            else:
                costs = {i: rand.randint(1, 5) for i in range(N)}
                if scheme == "binary":
                    costs[0] += 1 << 120
                if scheme == "prefix":
                    costs[N - 1] += 1 << 120
                if scheme == "ties":
                    costs.update({i: 0 for i in range(N) if i % 3})
                if scheme == "scaled":
                    costs = {i: v << 120 for i, v in costs.items()}
                (a, D), (b, _) = [core.midpoint(o, costs, range(n)) for o in order]
            yield f"{family}-{n}-{k}-{scheme}", str(r), a, b, D, edges


def check_part(a, b, edges, w):
    assert all(w) and sorted(i for g in w for i in g) == list(range(len(a)))
    idx = {i: k for k, g in enumerate(w) for i in g}
    assert all(idx[i] != idx[j] for i, j in edges)
    return sum(min(b[i] for i in g) - min(a[i] for i in g) for g in w)


def solve(method, a, b, D, edges, task, stats):
    def call(x, y, edges, p, q):
        if method == "B":
            if len({y.index(min(y))} | {v for t in edges for v in t}) > 11:
                raise e.Limit("endpoints")
            return core.kernel(x, y, edges, p, q)
        X = cover.greedy_cover(edges)
        if method == "C":
            if len(X) > 5:
                raise e.Limit("cover")
            return cover.kernel(x, y, edges, p, q, X)
        if method == "D":
            if len(d.promote(x, y, edges, p, q, X, "frontier")[0]) > 11:
                raise e.Limit("core")
            return d.kernel(x, y, edges, p, q, X)
        stat = {}
        try:
            return e.kernel(
                x,
                y,
                edges,
                p,
                q,
                range(len(x)) if method == "full" else X,
                mode=method if method in ("direct", "uniform", "auto") else "packed",
                reduce=method != "all",
                max_bits=24000,
                max_h=11,
                stats=stat,
            )
        finally:
            for k in ("h", "bits", "slots", "span"):
                stats[k] = max(stat.get(k, 0), stats.get(k, 0))
            stats["fallback"] = stats.get("fallback", 0) + int(
                stat.get("engine") == "fallback-D"
            )
            stats["calls"] = stats.get("calls", 0) + 1

    if task == "threshold":
        w = call(a, b, edges, 1, 3)
        return str(3 * check_part(a, b, edges, w) - len(w))
    l, h, left, right, _ = d.interval(a, b, D, edges, call)
    for w, val in ((left, l), (right, h)):
        assert F(check_part(a, b, edges, w), D * len(w)) == val
    return f"{l}|{h}"


def timer(sig, frame):
    raise TimeoutError


def bench(out):
    signal.signal(signal.SIGALRM, timer)
    samples = []
    cases = list(synthetic())
    rng = random.Random(40405)
    rng.shuffle(cases)
    for family, key, a, b, D, edges in cases:
        for task in ["threshold", "interval"]:
            ref = None
            modes = list(MODES)
            rng.shuffle(modes)
            for name in modes:
                row = dict(family=family, case=key, task=task, method=name)
                start = clock()
                try:
                    signal.setitimer(signal.ITIMER_REAL, 1.5)
                    result = solve(name, a, b, D, edges, task, row)
                    ns = clock() - start
                    if ref is None:
                        ref = result
                    assert result == ref, (row, result, ref)
                    row.update(status="exact", ns=ns, answer=result)
                except e.Limit as exc:
                    row["status"] = str(exc)
                except TimeoutError:
                    row["status"] = "timeout"
                finally:
                    signal.setitimer(signal.ITIMER_REAL, 0)
                if key == "0" and row["status"] == "exact":
                    tracemalloc.start()
                    try:
                        signal.setitimer(signal.ITIMER_REAL, 4)
                        assert solve(name, a, b, D, edges, task, {}) == ref
                        row["peak_bytes"] = tracemalloc.get_traced_memory()[1]
                    except TimeoutError:
                        row["trace_timeout"] = 1
                    finally:
                        signal.setitimer(signal.ITIMER_REAL, 0)
                        tracemalloc.stop()
                samples.append(row)
            assert ref is not None
    write(out / "bench.csv", samples)
    write(out / "summary.csv", list(summary(samples)))
    print("synthetic", len(samples), Counter(r["status"] for r in samples))
    print("max RSS KiB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def summary(rows):
    by = defaultdict(list)
    times = {}
    for r in rows:
        key = (r["family"], r["task"], r["method"])
        by[key].append(r)
        if r["status"] == "exact":
            times[key + (r["case"],)] = int(r["ns"])
    for (f, t, m), group in sorted(by.items()):
        good = [r for r in group if r["status"] == "exact"]
        s = dict(family=f, task=t, method=m, total=len(group), exact=len(good))
        for status in ("timeout", "endpoints", "cover", "core", "digits"):
            s[status] = sum(r["status"] == status for r in group)
        s["using_D"] = sum(int(r.get("fallback") or 0) > 0 for r in good)
        if good:
            s["median_ms"] = median(int(r["ns"]) for r in good) / 1e6
            s["max_ms"] = max(int(r["ns"]) for r in good) / 1e6
            s["peak_bytes"] = next(
                (r["peak_bytes"] for r in good if r.get("peak_bytes")), ""
            )
        paired = [
            times[f, t, "D", r["case"]] / int(r["ns"])
            for r in good
            if (f, t, "D", r["case"]) in times
        ]
        s["paired_D"] = len(paired)
        if paired:
            s["D_over_method"] = median(paired)
        yield s


if __name__ == "__main__":
    # Materialize for the writer, which first collects the union of keys.
    bench(Path(sys.argv[1]))
