"""Replay observed coordinates and counterfactual diagnostic replies."""

from collections import defaultdict
from functools import lru_cache
import gzip, json, random, sys
from pathlib import Path
from statistics import mean
from f04b import core, policy, tree
from f04c import solver as ordered
from . import solver
from .benchmark import write

ROOT = Path("results/F04_D")


def histories(r, timing):
    runs = r["runs"]
    n = len(r["ids"])
    assert n == len(set(r["ids"])) and sorted(r["hash_order"]) == list(range(n))
    for k in ("fixed", "A", "B", "AB"):
        u, v = runs[k]
        assert len(u["ns"]) == len(v["ns"]) == n and u["fail"] == v["fail"]
    fixed, A, B, J = [set(runs[k][0]["fail"]) for k in ("fixed", "A", "B", "AB")]
    assert not fixed and A and B and not A & B and A | B == J and len(J) < n
    failed = sorted(J)

    def durations(k, i):
        x, y = (t["ns"][i] for t in runs[k])
        return (x + y, x, y)[timing]

    cost = {i: durations("AB", i) for i in range(n)}
    order = sorted(range(n), key=lambda i: durations("fixed", i))
    a, d = core.midpoint(order, cost, failed)
    b, _ = core.midpoint(r["hash_order"], cost, failed)
    return a, b, d, [int(i in B) for i in failed]


def cases():
    with gzip.open(ROOT / "runs.json.gz") as stream:
        for r in json.load(stream):
            if r["status"] != "eligible":
                continue
            project = r["project"]
            stage = "dev" if project in ("pyflakes", "pycodestyle") else "held"
            if r["secondary"]:
                stage = "secondary"
            for t in range(3):
                yield stage + "-" + r["provenance"], project, r["case"], int(
                    r["strict"]
                ), t, histories(r, t)
    for stage, file in [
        ("transplant", ROOT.parent / "F04_C/join.json"),
        ("closure", ROOT / "closure.json"),
    ]:
        for r in json.loads(file.read_text()):
            if r["status"] == "eligible":
                yield stage, r["path"].split("/")[0], r["path"], 0, 0, tuple(
                    r[k] for k in ("a", "b", "D", "z")
                )


def sign(x):
    return int(x > 0) - int(x < 0)


def replay(panel, project, name, strict, timing, coords):
    a, b, D, z = coords
    m = len(z)
    truth = tree.score(a, b, z) / D
    start = core.State.new(m)

    @lru_cache(None)
    def exact(groups, neg):
        s = core.State(groups, neg)
        x, y = s.contract(a), s.contract(b)
        return solver.interval(x, y, D, neg)

    def evaluate(s):
        return exact(s.groups, s.neg)

    def deletion(log):
        drops = []
        for h, (pair, ans) in enumerate(log):
            if ans == "UNKNOWN":
                continue
            reduced = start
            for j, (test, result) in enumerate(log):
                if h != j and result != "UNKNOWN":
                    reduced = reduced.step(test, result)
            drops.append((pair, *evaluate(reduced)[:2]))
        return drops

    lo0, hi0 = evaluate(start)[:2]
    guess = sign(min(b) - min(a))
    if guess != sign(sum(b) - sum(a)):
        guess = 0
    meta = dict(
        panel=panel,
        project=project,
        case=name,
        strict=strict,
        timing=timing,
        m=m,
        difficult=int(m >= 4),
        truth=str(truth),
        free=core.winner(lo0, hi0),
        guess=guess,
        unsupported=int(bool(guess and not core.winner(lo0, hi0))),
        wrong_guess=int(bool(guess and guess != sign(truth))),
        width0=float(hi0 - lo0),
    )
    for condition, trials in [("clean", 1), ("unknown", 20), ("flip", 20)]:
        if timing and condition != "clean":
            continue
        for trial in range(trials):
            s = start
            log = []
            flipped = 0
            for budget in range(4):
                x, y = s.contract(a), s.contract(b)
                out = evaluate(s)
                lo, hi = out[:2]
                win = core.winner(lo, hi)
                if not flipped:
                    assert lo <= truth <= hi
                if condition == "clean":
                    assert ordered.bounds(x, y, D, s.neg, "sweep")[:2] == (lo, hi)
                    same = exact(s.groups, frozenset())
                    cap = core.bounds(x, y, D, s.neg, cap=5 if m <= 5 else 4)
                    for interval in (same, cap):
                        assert interval[0] <= lo <= hi <= interval[1]
                    assert lo0 <= lo <= hi <= hi0
                if condition == "clean" or budget == 3:
                    drops = deletion(log)
                    gl = min([lo] + [l for _, l, _ in drops])
                    gh = max([hi] + [h for _, _, h in drops])
                    if flipped <= 1:
                        assert gl <= truth <= gh
                    guard = core.winner(gl, gh)
                    row = dict(
                        meta,
                        condition=condition,
                        trial=trial,
                        budget=budget,
                        queries=len(log),
                        flips=flipped,
                        unknown=sum(v == "UNKNOWN" for _, v in log),
                        replies=json.dumps(log, separators=(",", ":")),
                        lo=str(lo),
                        hi=str(hi),
                        width=float(hi - lo),
                        win=win,
                        tie=int(lo == hi == 0),
                        error=int(bool(win and win != sign(truth))),
                        guard=guard,
                        guard_error=int(bool(guard and guard != sign(truth))),
                        pivots=json.dumps(
                            [p for p, l, h in drops if win and core.winner(l, h) != win]
                        ),
                        guard_lo=str(gl),
                        guard_hi=str(gh),
                    )
                    if condition == "clean":
                        row.update(
                            same=core.winner(*same[:2]),
                            cap=core.winner(*cap[:2]),
                            width_same=float(same[1] - same[0]),
                            width_cap=float(cap[1] - cap[0]),
                            tight=int(cap[-1]),
                        )
                    yield row
                if budget == 3 or win or lo == hi == 0:
                    continue
                pair = policy.select(s, x, y, out, "leverage", None)
                if pair is None:
                    continue
                assert pair not in [p for p, _ in log]
                i, j = pair
                correct = z[i] == z[j]
                u = random.Random(f"40404|{name}|{trial}|{i}|{j}").random()
                flip = condition == "flip" and u < 0.1
                flipped += flip
                answer = "SAME" if correct != flip else "DIFFERENT"
                if condition == "unknown" and u < 0.25:
                    answer = "UNKNOWN"
                log.append((pair, answer))
                s = s.step(pair, answer)
    exact.cache_clear()


def summary(rows):
    buckets = defaultdict(list)
    for r in rows:
        for group in (
            ["all"]
            + (["difficult"] if r["difficult"] else [])
            + (["explicit"] if r["strict"] else [])
        ):
            buckets[r["panel"], group, r["timing"], r["condition"], r["budget"]].append(
                r
            )
    for (panel, group, timing, cond, budget), rs in sorted(buckets.items()):
        item = dict(
            panel=panel,
            group=group,
            timing=timing,
            condition=cond,
            budget=budget,
            projects=len(set(r["project"] for r in rs)),
            cases=len(set(r["case"] for r in rs)),
            rows=len(rs),
        )
        for k in (
            "free",
            "same",
            "cap",
            "win",
            "error",
            "tie",
            "guard",
            "guard_error",
            "guess",
            "unsupported",
            "wrong_guess",
            "tight",
        ):
            if k in rs[0]:
                item[k] = sum(bool(r[k]) for r in rs)
        item.update(
            pivotal=sum(r["pivots"] != "[]" for r in rs),
            multi=sum(r["flips"] > 1 for r in rs),
            prevented=sum(r["error"] and not r["guard"] for r in rs),
            lost=sum(bool(r["win"] and not r["error"] and not r["guard"]) for r in rs),
        )
        for k in (
            "width0",
            "width",
            "width_cap",
            "width_same",
            "queries",
            "unknown",
            "flips",
        ):
            if k in rs[0]:
                item[k] = mean(r[k] for r in rs)
        if timing or cond != "clean" or budget != 3:
            yield item
            continue
        rng = random.Random(40404)
        clusters = sorted(set(r["project"] for r in rs))
        weights = [[r for r in rs if r["project"] == g] for g in clusters]
        draws = [
            rng.choices(range(len(clusters)), k=len(clusters)) for _ in range(4000)
        ]
        for k in ("free", "same", "cap", "width0", "width_same", "width_cap"):

            def diff(r):
                if k.startswith("width"):
                    return r[k] - r["width"]
                return int(bool(r["win"])) - int(bool(r[k]))

            values = [sum(map(diff, w)) for w in weights]
            boot = sorted(
                sum(values[i] for i in js) / sum(len(weights[i]) for i in js)
                for js in draws
            )
            item[k + "_gain"] = mean(map(diff, rs))
            item[k + "_p025"] = boot[99]
            item[k + "_p975"] = boot[3899]

        yield item


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    rows = [r for args in cases() for r in replay(*args)]
    print(len(rows), "audited rows")
    write(out / "effects.csv", list(summary(rows)))
    tmp = out / "utility.csv"
    write(tmp, rows)
    with gzip.GzipFile(str(tmp) + ".gz", "wb", mtime=0) as f:
        f.write(tmp.read_bytes())
    tmp.unlink()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
