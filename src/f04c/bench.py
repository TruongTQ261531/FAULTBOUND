"""Single-process, shuffled matched benchmarks. Run from repository root."""

import csv
import itertools
import json
import math
import random
import resource
import signal
import statistics
import sys
import tracemalloc
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from time import perf_counter_ns
from f04b import core, policy
from f04b.data import simulation
from . import solver, generic, cover


def archived():
    for file in sorted(Path("reference/F03R/results").glob("*_all.jsonl")):
        for cycle, label, m, D, a, b, meta in map(
            json.loads, file.read_text().splitlines()
        ):
            if (
                label != "duration-ml-APFDc"
                or not 6 <= m <= 40
                or meta["sign_identified"]
            ):
                continue
            name = f"{file.stem}:{cycle}"
            z = simulation(name, m, "two")
            pairs = [
                (i, j) for i, j in itertools.combinations(range(m), 2) if z[i] != z[j]
            ]
            if len(pairs) >= 3:
                yield name, a, b, D, set(pairs[:3]), z


def inputs():
    for kind, n, r in [
        ("path", 8, 7),
        ("path", 24, 4),
        ("path", 24, 7),
        ("path", 160, 4),
        ("path", 160, 7),
        ("path", 1000, 4),
        ("path", 1000, 7),
        ("star", 32, 9),
        ("clique", 32, 9),
        ("matching", 32, 8),
        ("star", 256, 24),
    ]:
        for i in range(11):
            name = f"{kind}-{n}-{r}"
            rng = random.Random(f"40403|{name}|{i}")
            a, b = ([rng.randrange(1, 100000) for _ in range(n)] for _ in range(2))
            a[1] = b[0] = 0
            if kind == "star":
                e = {(0, j) for j in range(1, r)}
            if kind == "path":
                e = {(j - 1, j) for j in range(1, r)}
            if kind == "clique":
                e = set(itertools.combinations(range(r), 2))
            if kind == "matching":
                e = {(j, j + 1) for j in range(0, r, 2)}
            yield name, str(i), a, b, 100000, e, ()
    for row in list(itertools.islice(archived(), 15)) + list(
        itertools.islice((z for z in archived() if z[0].startswith("paint")), 15)
    ):
        yield "ABB", *row


def threshold(method, a, b, e, p, q, stats):
    if method == "B":
        return core.kernel(a, b, e, p, q)
    if method == "cover":
        return cover.kernel(a, b, e, p, q)
    if method == "cp":
        return generic.kernel(a, b, e, p, q, seconds=1)
    return solver.kernel(a, b, e, p, q, method, stats)


def interval(method, a, b, D, e):
    if method == "B":
        return core.bounds(a, b, D, e)
    if method not in ("cover", "cp"):
        return solver.bounds(a, b, D, e, method)

    def upper(x, y):
        p, q = 0, 1
        while True:
            part = threshold(method, x, y, e, p, q, None)
            v, k = core.value(x, y, part), len(part)
            if v * q == p * k:
                return Fraction(v, D * k), part
            p, q = v, k

    hi, right = upper(a, b)
    low, left = upper(b, a)
    return -low, hi, left, right, True


def session(method, a, b, D, z):
    s = core.State.new(len(a))
    history = []
    for turn in range(4):
        x, y = s.contract(a), s.contract(b)
        out = interval(method, x, y, D, s.neg)
        history.append(out[:2])
        if core.winner(*out[:2]) or turn == 3:
            break
        pair = policy.select(s, x, y, out, "leverage", None)
        if not pair:
            break
        history.append(pair)
        s = s.step(pair, "SAME" if z[pair[0]] == z[pair[1]] else "DIFFERENT")
    return history


def interrupt(*_):
    raise TimeoutError


def run(out, extra=False):
    out.mkdir(exist_ok=True, parents=True)
    signal.signal(signal.SIGALRM, interrupt)
    rng = random.Random(40403)
    records = []
    for cell, case, a, b, D, e, z in inputs():
        n = len(a)
        large = cell == "star-256-24"
        methods = (
            ["B", "heap", "sort", "all", "hungarian", "monge"] if not large else []
        )
        if n <= 40 or large:
            methods += ["cp"] if not large else []
        if len(cover.greedy_cover(e)) <= 4:
            methods.append("cover")
        if extra:
            if large:
                continue
            methods = ["monge", "sweep", "heap", "B", "sort"]
        # For the large star, compare against lazy cuts (B capped interval, C threshold).
        if large:
            methods += ["lazy"]
        for task in ["threshold", "interval"] + (["session"] if z else []):
            rng.shuffle(methods)
            expected = None
            for alg in methods:
                stats = {}

                def call():
                    if task == "threshold":
                        if alg == "lazy":
                            cuts = set()
                            while True:
                                part = solver.kernel(a, b, cuts, 1, 3)
                                bad = core.violated(part, e)
                                if not bad:
                                    return part
                                cuts.add(bad[0])
                                if len(cuts) > 10:
                                    raise TimeoutError
                        return threshold(alg, a, b, e, 1, 3, stats)
                    if task == "interval":
                        if alg == "lazy":
                            ans = core.bounds(a, b, D, e, cap=10)
                            if not ans[-1]:
                                raise TimeoutError
                            return ans
                        return interval(alg, a, b, D, e)
                    return session(alg, a, b, D, z)

                row = dict(
                    cell=cell,
                    case=case,
                    n=n,
                    r=len({b.index(min(b))} | set(itertools.chain(*e))),
                    task=task,
                    algorithm=alg,
                    status="exact",
                )
                start = perf_counter_ns()
                try:
                    signal.setitimer(signal.ITIMER_REAL, 3)
                    ans = call()
                    row["ns"] = perf_counter_ns() - start
                except TimeoutError:
                    row.update(status="censored", ns=perf_counter_ns() - start)
                    records.append(row)
                    continue
                finally:
                    signal.setitimer(signal.ITIMER_REAL, 0)
                if task == "threshold":
                    assert not core.violated(ans, e)
                    result = 3 * core.value(a, b, ans) - len(ans)
                elif task == "interval":
                    result = ans[:2]
                else:
                    result = ans
                if expected is None:
                    expected = result
                assert expected == result, (row, expected, result)
                row.update(stats)
                row["output"] = str(result)
                # Separate invocation for allocation peak. Keep timer results clean.
                if task == "threshold" or cell == "ABB" or case == "0":
                    tracemalloc.start()
                    try:
                        signal.setitimer(signal.ITIMER_REAL, 6)
                        call()
                        row["bytes"] = tracemalloc.get_traced_memory()[1]
                    except TimeoutError:
                        row["memory_censored"] = 1
                    finally:
                        signal.setitimer(signal.ITIMER_REAL, 0)
                        tracemalloc.stop()
                records.append(row)
        if case == "0":
            print(cell, flush=True)
    write(out / "bench.csv", records)
    print("process max RSS KiB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    summarize(out, records)


def write(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=list(dict.fromkeys(k for row in rows for k in row)),
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(rows)


def summarize(out, rows):
    groups = defaultdict(list)
    by_case = {}
    for r in rows:
        groups[r["cell"], r["task"], r["algorithm"]].append(r)
        if r["status"] == "exact":
            by_case[r["cell"], r["task"], r["case"], r["algorithm"]] = r["ns"]
    summary = []
    for (cell, task, alg), cases in sorted(groups.items()):
        done = [r for r in cases if r["status"] == "exact"]
        line = dict(
            cell=cell, task=task, algorithm=alg, total=len(cases), exact=len(done)
        )
        for metric in (
            "ns",
            "bytes",
            "prep",
            "matrix",
            "selection",
            "dp",
            "reconstruction",
            "retained",
        ):
            vals = sorted(r[metric] for r in done if metric in r)
            if vals:
                line[metric + "_median"] = statistics.median(vals)
                line[metric + "_p95"] = vals[math.ceil(0.95 * len(vals)) - 1]
                if metric == "bytes":
                    line["peak"] = max(vals)
        for other in ["B", "heap", "sort", "all", "monge"]:
            ratios = [
                by_case[cell, task, r["case"], other] / r["ns"]
                for r in done
                if (cell, task, r["case"], other) in by_case
            ]
            if ratios:
                line[other + "_over_this"] = round(statistics.median(ratios), 4)
        summary.append(line)
    write(out / "bench_summary.csv", summary)


if __name__ == "__main__":
    run(Path(sys.argv[1]), "--extra" in sys.argv)
