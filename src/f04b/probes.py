"""Structural tests, small decision counterexamples and kernel timings."""

from .core import bounds, upper, value, kernel, State, winner
from .data import R, table, simulation, development
from .policy import BASE, select
from .tree import Tree
from itertools import combinations, permutations
from fractions import Fraction
from functools import lru_cache
import random, json, statistics, time, resource


def examples():
    found = {}
    for a in combinations(range(1, 7), 4):
        for b in permutations(range(1, 7), 4):
            t = Tree(a, b)
            m = t.all
            if any(c == m for c in t.classes):
                continue

            def benefit(s, u, v):
                def fixed(x):
                    return any(c & x == x for c in t.classes)

                return Fraction(
                    sum(y.bit_count() for y in (u, v) if fixed(y)), s.bit_count()
                ) - int(fixed(s))

            for pair, x, y in t.choices(m):
                for s in (x, y):
                    for e, u, v in t.choices(s):
                        initial = t.masks[e]
                        before = benefit(m, initial, m ^ initial)
                        after = benefit(s, u, v)
                        if after > before and "increasing" not in found:
                            found["increasing"] = dict(
                                a=a,
                                b=b,
                                first=pair,
                                same=s == x,
                                next=e,
                                before=str(before),
                                after=str(after),
                            )
            root = t.solve(m, "worst")[0]
            for alg in ["minimax", "split", "adaptive"]:
                if alg in found:
                    continue
                p = (
                    t.pick(m, alg)
                    if alg != "adaptive"
                    else select(State.new(4), a, b, bounds(a, b, 6), alg, None)
                )
                v = t.masks[p]
                inc = 1 + max(t.solve(r, "worst")[0] for r in (v, m ^ v))
                if inc > root:
                    found[alg] = dict(
                        a=a,
                        b=b,
                        optimal_depth=root,
                        first=t.solve(m, "worst")[1],
                        greedy_first=p,
                        best_depth_after_greedy=inc,
                    )
            if len(found) == 4:
                return found
    raise AssertionError(found)


def color_test():
    count = 0
    for n in range(1, 6):
        edges = list(combinations(range(n), 2))
        for mask in range(1 << len(edges)):
            neg = {(i, j) for k, (i, j) in enumerate(edges) if mask >> k & 1}
            neg.update((i, n) for i in range(n))
            a = tuple(range(1, n + 2))
            b = (*range(1, n + 1), n + 2)
            # Direct enumeration of graph colorings via restricted growth strings.
            from .tree import assignments

            chi = min(
                max(z) + 1
                for z in assignments(n)
                if all(j == n or z[i] != z[j] for i, j in neg)
            )
            assert upper(a, b, neg)[0] == Fraction(1, 1 + chi)
            count += 1
    return count


def generic(a, b, edges):
    # Full-set DP, exact at threshold zero. No center transformation.
    n = len(a)
    weights = {}
    for mask in range(1, 1 << n):
        if any(mask >> i & 1 and mask >> j & 1 for i, j in edges):
            continue
        s = [i for i in range(n) if mask >> i & 1]
        weights[mask] = min(b[i] for i in s) - min(a[i] for i in s)

    @lru_cache(None)
    def solve(mask):
        if not mask:
            return 0
        first = mask & -mask
        rest = mask ^ first
        s = rest
        best = None
        while True:
            if s | first in weights:
                v = weights[s | first] + solve(rest ^ s)
                if best is None or v > best:
                    best = v
            if not s:
                return best
            s = (s - 1) & rest

    return solve((1 << n) - 1)


def benchmark():
    rng = random.Random(40427)
    rows = []
    for n in [8, 11, 14, 100, 1000]:
        for r in [3, 5, 7]:
            timings = {}
            for rep in range(7):
                a, b = [rng.sample(range(1, 4 * n + 1), n) for _ in range(2)]
                ids = [b.index(min(b))]
                ids += rng.sample([i for i in range(n) if i not in ids], r - 1)
                neg = {tuple(sorted((ids[i], ids[i + 1]))) for i in range(r - 1)}
                opts = ["trim", "full"] + (["generic"] if n <= 14 else [])
                rng.shuffle(opts)
                checks = set()
                for mode in opts:
                    start = time.perf_counter_ns()
                    if mode == "generic":
                        v = generic(a, b, neg)
                    else:
                        v = value(a, b, kernel(a, b, neg, 0, 1, mode == "trim"))
                    timings.setdefault(mode, []).append(
                        (time.perf_counter_ns() - start) / 1e6
                    )
                    checks.add(v)
                assert len(checks) == 1
            for mode, ms in timings.items():
                rows.append(
                    dict(
                        n=n,
                        r=r,
                        method=mode,
                        median_ms=statistics.median(ms),
                        samples_ms=ms,
                    )
                )
    table("kernel.csv", rows)


def critical():
    d = json.loads((R / "pilot.json").read_text())["matched"]["1012"]["APFDc"]
    a, b, D = d["left"], d["right"], d["denominator"]
    rows = []
    for model in ["two", "sqrt", "singleton", "reversal"]:
        z = (
            simulation("1012", 18, model)
            if model in ("two", "sqrt")
            else (list(range(18)) if model == "singleton" else [0] * 17 + [1])
        )
        for pol in BASE:
            rng = random.Random("40427|1012|" + model + "|pair")
            s = State.new(18)
            l, h = Fraction(-1), Fraction(1)
            for step in range(10):
                x, y = s.contract(a), s.contract(b)
                it = bounds(x, y, D, s.neg, 4)
                l, h = max(l, it[0]), min(h, it[1])
                if winner(l, h) or l == h:
                    break
                pair = select(s, x, y, it, pol, rng)
                if not pair:
                    break
                res = "SAME" if z[pair[0]] == z[pair[1]] else "DIFFERENT"
                s = s.step(pair, res)
                lo, hi, *_, ok = bounds(s.contract(a), s.contract(b), D, s.neg, 4)
                rows.append(
                    dict(
                        model=model,
                        policy=pol,
                        step=step + 1,
                        pair=pair,
                        critical=17 in pair,
                        answer=res,
                        lower=str(max(l, lo)),
                        upper=str(min(h, hi)),
                        attained=ok,
                    )
                )
    table("critical_paths.csv", rows)


def cap_audit():
    rows = []
    rng = random.Random(40427)
    for src, group, name, model, a, b, D, z, mat, n in development():
        if model != "two" or src.endswith("first") or not 6 <= len(a) <= 9:
            continue
        # All these development cases. Compare equal states, five negative answers
        # sampled from the true cross-bin pairs, irrespective of outcomes.
        valid = [e for e in combinations(range(len(a)), 2) if z[e[0]] != z[e[1]]]
        if len(valid) < 5:
            continue
        neg = set(rng.sample(valid, 5))
        low, high, *_ = bounds(a, b, D, neg)
        for cap in [1, 3, 4, 5, 6, 9]:
            l, h, *_, ok = bounds(a, b, D, neg, cap)
            assert l <= low <= high <= h
            rows.append(
                dict(
                    case=name,
                    cap=cap,
                    exact=ok,
                    gap=float(h - l - high + low),
                    lost=int(winner(l, h) != winner(low, high)),
                )
            )
    table("caps.csv", rows)


if __name__ == "__main__":
    print(json.dumps(examples(), indent=2))
    print("coloring checks", color_test())
    critical()
    cap_audit()
    benchmark()
    print("peak KiB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
