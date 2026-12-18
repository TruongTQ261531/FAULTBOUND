import os, math
import json, gzip, hashlib, csv, random, collections
from pathlib import Path
from fractions import Fraction as F
from .core import State, bounds
from .inject import MODULES

A = Path("results/F04_A_20261218_203059")
R = Path("results/F03_R_20261218_191926")
B = Path(os.environ.get("F04B_OUTPUT", "results/F04_B"))


def table(name, rows):
    with (B / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def simulation(name, m, model):
    rng = random.Random("40427|" + name + "|" + model)
    k = 2 if model == "two" else math.ceil(m**0.5)
    return tuple(rng.randrange(k) for i in range(m))


def development():
    certs = {
        (r["source"], r["cycle"], r["pair"]): r
        for r in map(
            json.loads, (A / "rerun/certificates.jsonl").read_text().splitlines()
        )
    }
    n = 0
    for file in sorted(Path("reference/F03R/results").glob("*.jsonl")):
        assert (
            file.read_bytes()
            == (Path("reference/F04A/inputs") / file.name).read_bytes()
        )
        for c, label, m, D, a, b, meta in map(
            json.loads, file.read_text().splitlines()
        ):
            n += 1
            lo, hi, *_ = bounds(a, b, D)
            assert (lo, hi) == (F(meta["low"]), F(meta["high"]))
            mat = meta["material_possible"]
            if mat:
                cert = certs.pop((file.stem, c, label))
                for t, key in [(F(0), "whole_component"), (F(1, 50), "component_002")]:
                    group = cert[key]
                    s = State.new(m)
                    for j in group[1:]:
                        s = s.step((group[0], j), "SAME")
                    l, u, *_ = bounds(s.contract(a), s.contract(b), D)
                    assert (-l if cert["winner"] == "A" else u) < t
            if label != "duration-ml-APFDc":
                continue
            name = f"{file.stem}:{c}"
            for model in ["two", "sqrt"]:
                yield (
                    file.stem,
                    file.stem.split("_")[0],
                    name,
                    model,
                    a,
                    b,
                    D,
                    simulation(name, m, model),
                    int(mat),
                    0,
                )
    assert n == 5196 and not certs
    pilot = json.loads((R / "pilot.json").read_text())["matched"]
    pairs = list(csv.DictReader((A / "activemq_pairs.csv").open()))
    assert len(pairs) == 314
    branches = []
    for pr, d in pilot.items():
        z = d["APFDc"]
        a, b, D = z["left"], z["right"], z["denominator"]
        assert bounds(a, b, D)[:2] == (F(z["low"]), F(z["high"]))
        for row in pairs:
            if row["pr"] != pr:
                continue
            p = int(row["i"]), int(row["j"])
            s = State.new(len(a)).step(p, "SAME")
            l, u, *_ = bounds(s.contract(a), s.contract(b), D)
            margin = -l if pr == "1012" else u
            assert margin == F(row["max_challenger"])
            if pr == "1012" and 17 in p and row["goal"] == "strict_winner":
                assert d["failure_index"][17].endswith(
                    "BrokerQueueNetworkWithDisconnectTest"
                )
                for res in ("SAME", "DIFFERENT"):
                    s = State.new(len(a)).step(p, res)
                    l, u, pl, ph, ok = bounds(s.contract(a), s.contract(b), D, s.neg)

                    def expand(w):
                        return [[v for i in g for v in s.groups[i]] for g in w]

                    assert ok
                    branches.append(
                        dict(
                            i=p[0],
                            j=p[1],
                            answer=res,
                            lower=str(l),
                            upper=str(u),
                            lower_float=float(l),
                            upper_float=float(u),
                            QTF_wins=l > 0,
                            excludes_002=l > F(-1, 50),
                            min_witness=expand(pl),
                            max_witness=expand(ph),
                        )
                    )
        for model in ("two", "sqrt"):
            yield (
                "activemq",
                "activemq",
                pr,
                model,
                a,
                b,
                D,
                simulation(pr, len(a), model),
                int(z["material_possible"]),
                d["n"],
            )
    assert len(branches) == 34
    table("critical.csv", branches)
    print(
        "Verified 5196 intervals, 2382 ABB certificate contractions and 314 ActiveMQ rows"
    )


PINS = {
    "bears": "550d2a5dc8f81ee6949345833b82d9626cd083ae69dfe87400a993aecff8b8bf",
    "bugswarm": "7fed50455b33225469543bdcff568b2581a928a05ba0d3fc9686854d2d227dd5",
    "defects4j": "7ede040989537c60c26ff2145d4975496316223acb24b28fb1fde53c5ad03248",
}


def synthetic(source, group, name, tests):
    ids = sorted(
        [t for t in tests if tests[t] is not None], key=lambda t: digest("id|" + t)
    )

    def ranks(order):
        pos = {x: i + 1 for i, x in enumerate(order)}
        return [pos[x] for x in ids]

    return (
        source,
        group,
        name,
        "constructed",
        ranks(sorted(tests)),
        ranks(sorted(tests, key=lambda t: digest("40427|" + t))),
        len(tests),
        tuple(tests[i] for i in ids),
        0,
        len(tests),
    )


def external(root):
    audit = {}
    for source, h in PINS.items():
        f = root / "MFCI-Bench/data/eval" / (source + ".jsonl.gz")
        assert hashlib.sha256(f.read_bytes()).hexdigest() == h
        seen = set()
        keys = set()
        bugs = collections.Counter()
        rejected = []
        for idx, line in enumerate(gzip.open(f)):
            d = json.loads(line)
            names = [v["test_name"] for v in d["failures"]]
            files = [x for c in d["component_bugs"] for x in c["changed_files"]]
            group = source + "-" + digest(d["project"])[:10]
            label = {v["test_name"]: v["ground_truth_bug"] for v in d["failures"]}
            key = group, tuple(sorted(x["bug_id"] for x in d["component_bugs"]))
            assert (
                2 <= len(key[1]) == d["num_bugs"] <= 5
                and len(names) == d["num_failures"]
            )
            assert set(label.values()) == set(key[1]) and len(set(files)) == len(files)
            assert min(collections.Counter(label.values()).values()) >= 2
            assert d["build_id"] not in keys
            keys.add(d["build_id"])
            if key in seen or len(names) != len(set(names)):
                rejected.append(idx)
                continue
            seen.add(key)
            bugs.update((group, x) for x in key[1])
            yield synthetic(source, group, source + "-" + str(idx), label)
        assert len(keys) == 150
        audit[source] = dict(
            sha256=h,
            kept=len(seen),
            duplicates=rejected,
            distinct_components=len(bugs),
            used_multiple_times=sum(n > 1 for n in bugs.values()),
        )
    for mod in MODULES:
        r = json.loads((root / "inject" / (mod + ".json")).read_text())
        cases = r.pop("cases")
        r["accepted"] = [c["sites"] for c in cases]
        audit[mod] = r
        for c in cases:
            yield synthetic(
                "inject", mod, mod + "-" + "-".join(map(str, c["sites"])), c["tests"]
            )
    (B / "external.json").write_text(json.dumps(audit, indent=2) + "\n")
