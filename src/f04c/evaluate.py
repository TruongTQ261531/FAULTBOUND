"""Analyze the locked panel. No execution of subject code."""

import collections
import csv
import gzip
import io
import json
import random
import statistics
import sys
from pathlib import Path
from f04b.core import midpoint
from .collect import DEV
from .policies import Decision, POLICIES


def table(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def contrasts(out, rows):
    projects = collections.defaultdict(dict)
    for r in rows:
        if (
            r["panel"] == "held"
            and r["budget"] == 3
            and r["mode"] == "median"
            and r["regime"] == "clean"
            and not r["cap"]
            and not r["half"]
        ):
            case = projects[r["project"]].setdefault(
                r["case"], collections.defaultdict(list)
            )
            case[r["policy"]].append(r["correct"])
    paired = []
    for p, group in projects.items():
        for name, pols in group.items():
            paired.append(
                dict(
                    project=p,
                    case=name,
                    **{k: statistics.mean(v) for k, v in pols.items()},
                )
            )
    table(out / "paired.csv", paired)
    summary = []
    for pol in POLICIES[1:]:
        rng = random.Random(40403)
        delta = {
            p: [r[pol] - r["leverage"] for r in paired if r["project"] == p]
            for p in projects
        }

        def effect(cluster):
            return statistics.mean(x for p in cluster for x in delta[p])

        boot = sorted(
            effect(rng.choices(list(projects), k=len(projects))) for _ in range(4000)
        )
        loo = (
            [effect([p for p in projects if p != k]) for k in projects]
            if len(projects) > 1
            else [None]
        )
        summary.append(
            dict(
                policy=pol,
                projects=len(projects),
                cases=len(paired),
                diff=effect(projects),
                lower=boot[99],
                upper=boot[3899],
                loo_min=min(loo),
                loo_max=max(loo),
            )
        )
    table(out / "effects.csv", summary)


def evaluate(ids, data, out):
    rows = []
    profile = []
    for base, panel in zip(ids, data, strict=True):
        project = base["project"]
        assert project == panel["project"]
        n = len(base["ids"])
        order = sorted(
            range(n), key=lambda i: sum(r["ns"][i] for r in base["baseline"])
        )
        assert len(set(base["ids"])) == n
        single = panel["single"]
        profile.append(
            dict(
                project=project,
                tests=n,
                sites=len(base["sites"]),
                stable=len(single),
                trials=len(panel["trials"]),
                pairs=len(panel["pairs"]),
                singles=json.dumps(collections.Counter(x[1] for x in panel["audit"])),
                joint=json.dumps(collections.Counter(x[2] for x in panel["trials"])),
            )
        )
        for j, pair in enumerate(panel["pairs"]):
            name = f"{project}.{j}"
            left, right = [single[str(i)] for i in pair["sites"]]
            x, y = [set(t[0]["kill"]) for t in (left, right)]
            assert x and y and not x & y
            assert all(
                r["kill"] == group[0]["kill"] for group in (left, right) for r in group
            )
            failed = sorted(x | y)
            assert 3 <= len(failed) <= 6 and len(failed) < n
            z = tuple(int(i in y) for i in failed)
            singles = left + right
            costs = [sum(r["ns"][i] for r in singles) for i in failed]
            batch = sum(r["elapsed"] for r in singles) / 2
            assert len(pair["runs"]) == 3 and all(
                r["kill"] == failed for r in pair["runs"]
            )
            for mode in ["median", "0", "1", "2"]:
                times = {
                    i: (
                        statistics.median(r["ns"][i] for r in pair["runs"])
                        if mode == "median"
                        else pair["runs"][int(mode)]["ns"][i]
                    )
                    for i in range(n)
                }
                a, D = midpoint(order, times, failed)
                b, _ = midpoint(base["order"], times, failed)
                decision = Decision(a, b, D)
                plans = [(3, "clean", 0, False)]
                if mode == "median":
                    plans.extend((k, "clean", 0, False) for k in [0, 1, 2, 4, 5])
                    plans.extend(
                        [
                            (3, "clean", 0, True),
                            (3, "clean", 6, False),
                            (3, "clean", 5 if len(z) <= 5 else 4, False),
                            (3, "missing", 0, False),
                            (3, "flip", 0, False),
                        ]
                    )
                for h, regime, cap, half in plans:
                    for pol in POLICIES:
                        for seed in range(
                            20 if pol == "uniform" or regime != "clean" else 1
                        ):
                            r = decision.trajectory(
                                name, z, costs, pol, h, seed, regime, cap, half
                            )
                            r.update(
                                project=project,
                                panel="dev" if project == DEV else "held",
                                mode=mode,
                                m=len(z),
                                batch_ns=batch,
                                full_cost_ns=sum(costs) / 2,
                            )
                            rows.append(r)
                decision.solve.cache_clear()
                decision.verify.cache_clear()
                decision.hull.cache_clear()
        print(project, len(panel["pairs"]), flush=True)
    table(out / "cohort.csv", profile)
    with gzip.GzipFile(
        str(out / "policies.csv.gz"), "wb", mtime=0
    ) as g, io.TextIOWrapper(g, newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    keys = "panel mode regime budget cap half policy".split()
    groups = collections.defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in keys)].append(r)
    metrics = "correct false abstain queries unknown flips cost_ns batch_ns full_cost_ns regret bound".split()
    summary = []
    for key, records in sorted(groups.items()):
        summary.append(
            dict(
                zip(keys, key),
                cases=len({r["case"] for r in records}),
                trials=len(records),
                recovered=sum(r["direction"] != r["before"] for r in records),
                **{k: statistics.mean(r[k] for r in records) for k in metrics},
            )
        )
    table(out / "policy_summary.csv", summary)
    contrasts(out, rows)


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    evaluate(
        json.loads((root / "ids.json").read_bytes()),
        json.loads((root / "panel.json").read_bytes()),
        out,
    )
