"""Independent readback of frozen D interventions. No new rankings or labels."""

import csv, gzip, json, sys
from collections import Counter
from pathlib import Path
from fractions import Fraction as F
from .benchmark import ROOT, write, solve


def sign(x):
    return (x > 0) - (x < 0)


def recreate(r, t):
    data = r["runs"]
    fixed, A, B, J = (
        [set(row["fail"]) for row in data[k]] for k in ("fixed", "A", "B", "AB")
    )
    assert all(i == j for i, j in (fixed, A, B, J))
    assert not fixed[0] and A[0] and B[0] and not A[0] & B[0] and A[0] | B[0] == J[0]
    n = len(r["ids"])
    failures = sorted(J[0])

    def effort(k):
        x, y = [obs["ns"] for obs in data[k]]
        assert len(x) == len(y) == n
        return [i + j for i, j in zip(x, y)] if t == 0 else [x, y][t - 1]

    costs = effort("AB")

    def coords(order):
        assert sorted(order) == list(range(n))
        clock = 0
        points = {}
        for i in order:
            points[i] = clock + costs[i]
            clock += 2 * costs[i]
        return [points[i] for i in failures]

    a = coords(sorted(range(n), key=effort("fixed").__getitem__))
    b = coords(r["hash_order"])
    D = 2 * sum(costs)
    z = [int(i in A[0]) for i in failures]
    truth = F(
        sum(
            min(v for v, t in zip(b, z) if t == k)
            - min(v for v, t in zip(a, z) if t == k)
            for k in (0, 1)
        ),
        2 * D,
    )
    return a, b, D, z, truth


def contract(a, b, z, replies):
    ids = list(range(len(z)))
    neg = []
    for (i, j), v in replies:
        assert (v == "SAME") == (z[i] == z[j])
        if v == "SAME":
            ids = [ids[i] if k == ids[j] else k for k in ids]
        else:
            assert v == "DIFFERENT"
            neg.append((i, j))
    groups = list(dict.fromkeys(ids))
    edges = {
        tuple(sorted((groups.index(ids[i]), groups.index(ids[j])))) for i, j in neg
    }

    def project(x):
        return [min(v for v, g in zip(x, ids) if g == j) for j in groups]

    return project(a), project(b), edges


def verify(out):
    with gzip.open(ROOT / "runs.json.gz") as file:
        records = {
            r["case"]: r
            for r in json.load(file)
            if r["status"] == "eligible"
            and not r["secondary"]
            and r["project"] not in ("pyflakes", "pycodestyle")
        }
    assert len(records) == 28
    with (ROOT / "intent_review.csv").open() as file:
        report = {r["patch_prefix"]: r["issue"] for r in csv.DictReader(file)}
    hindsight = {
        r["case"]: r["answers"] for r in json.loads((ROOT / "minimum.json").read_text())
    }
    rows = []
    with gzip.open(ROOT / "utility.csv.gz", "rt") as stream:
        for row in csv.DictReader(stream):
            if row["condition"] != "clean" or not row["panel"].startswith("held-"):
                continue
            case = row["case"]
            t = int(row["timing"])
            r = records[case]
            a, b, D, z, value = recreate(r, t)
            assert value == F(row["truth"])
            one = sign(min(b) - min(a))
            many = sign(sum(b) - sum(a))
            guess = one if one == many else 0
            assert guess == int(row["guess"]) and value
            x, y, edges = contract(a, b, z, json.loads(row["replies"]))
            expected = f"{row['lo']}|{row['hi']}"
            stat = {}
            for method in ("B", "C", "D", "direct", "auto"):
                details = {}
                assert solve(method, x, y, D, edges, "interval", details) == expected
                if method == "auto":
                    stat = details
            lo, hi = F(row["lo"]), F(row["hi"])
            assert lo <= value <= hi
            win = int(lo > 0) - int(hi < 0)
            assert win == int(row["win"]) and win in (0, sign(value))
            issues = [report.get(r[key][:7]) for key in ("A", "B")]
            dual = int(bool(r["strict"] and all(issues) and issues[0] != issues[1]))
            rows.append(
                dict(
                    case=case,
                    project=r["project"],
                    panel=r["provenance"],
                    timing=t,
                    budget=int(row["budget"]),
                    explicit=int(r["strict"]),
                    issues=dual,
                    truth=str(value),
                    one=one,
                    singletons=many,
                    agree=abs(guess),
                    wrong=int(bool(guess and guess != sign(value))),
                    strict=win,
                    same=int(row["same"]),
                    cap=int(row["cap"]),
                    lo=str(lo),
                    hi=str(hi),
                    hindsight=len(hindsight[case])
                    if hindsight[case] is not None
                    else ">3",
                    fallback_D=stat["fallback"],
                    calls=stat["calls"],
                )
            )
    assert (
        len(rows) == len({(r["case"], r["timing"], r["budget"]) for r in rows}) == 336
    )
    write(out / "histories.csv", rows)
    for panel in ("historical", "reconstructed"):
        for t in (0, 1, 2):
            sub = [r for r in rows if r["panel"] == panel and r["timing"] == t]
            first = [r for r in sub if r["budget"] == 0]
            print(
                panel,
                t,
                len(first),
                "agree",
                sum(r["agree"] for r in first),
                "wrong",
                sum(r["wrong"] for r in first),
                "strict",
                [
                    sum(bool(r["strict"]) for r in sub if r["budget"] == b)
                    for b in range(4)
                ],
                "rows using D",
                sum(r["fallback_D"] > 0 for r in sub),
            )
            if t or panel != "historical":
                continue
            assert sum(r["agree"] and not r["strict"] for r in first) == 6
            assert sum(r["wrong"] for r in first) == 4 and all(
                not r["strict"] for r in sub if r["wrong"]
            )
            assert (
                sum(r["issues"] for r in first) == 10
                and sum(r["issues"] * r["wrong"] for r in first) == 1
            )
            print("hindsight", Counter(r["hindsight"] for r in first))
    print(len(rows), "fixed comparisons per method, all exact")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
