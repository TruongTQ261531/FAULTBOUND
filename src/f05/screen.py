"""Collect paired interventions without viewing or computing schedule outcomes."""

import gzip, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from .collect import execute, h, sha
from .mine import config


def reason(r):
    fixed, A, B, joint = [
        set(r["runs"][mode][0]["fail"]) for mode in ("fixed", "A", "B", "AB")
    ]
    if not A or not B:
        return "no single signal"
    if A & B:
        return "shared trigger"
    if A | B != joint:
        return "interaction"
    if len(joint) == len(r["ids"]):
        return "no pass"
    if any(sum(sum(v["ns"]) for v in r["runs"][key]) <= 0 for key in ("fixed", "AB")):
        return "zero total cost"


def observe(args):
    root, remote, p, folder, deadline = args
    repo = root / remote.split("/")[1]
    # This is a child process. F04-D files and project settings on disk are immutable.
    h.LAYOUT[repo.name] = config()[remote]["layout"]
    r = {k: p[k] for k in ("case", "A", "B", "provenance")}
    r.update(project=repo.name, runs={}, attempts=[])

    def save(status):
        r["status"] = status
        dump(folder / (p["case"] + ".json.gz"), r)
        print(p["case"], r["phase"], status, flush=True)

    def call(mode, trace=False):
        r["phase"] = "trace" if trace else mode
        if time.time() + (62 if trace else 32) > deadline:
            return dict(error="total time limit")
        v = execute(repo, p, mode, trace)
        r["attempts"].append(
            [r["phase"], v["elapsed"], len(v.get("order", [])), v.get("error")]
        )
        return v

    for mode in ("fixed", "A", "B", "AB"):
        batch = []
        for _ in range(2):
            v = call(mode)
            if "error" in v:
                return save(v["error"])
            batch.append(v)
        if mode == "fixed":
            ids = sorted(
                set.intersection(
                    *[
                        {i for i, (fail, _) in x["calls"].items() if not fail}
                        for x in batch
                    ]
                )
            )
            r["ids"] = list(map(sha, ids))
            if not ids:
                return save("empty")
            lookup = {v: j for j, v in enumerate(ids)}
        if any(not x["calls"].keys() >= lookup.keys() for x in batch):
            return save("incomplete")
        r["runs"][mode] = [
            dict(
                ns=[x["calls"][i][1] for i in ids],
                fail=[j for j, i in enumerate(ids) if x["calls"][i][0]],
                order=[lookup[v] for v in x["order"] if v in lookup],
            )
            for x in batch
        ]
        if r["runs"][mode][0]["fail"] != r["runs"][mode][1]["fail"]:
            return save("unstable")
    error = reason(r)
    if error:
        return save(error)
    trace = call("fixed", True)
    if "error" in trace:
        return save(trace["error"])
    if any(i not in trace["calls"] or trace["calls"][i][0] for i in ids):
        return save("trace lost baseline pass")
    lines = [set(map(tuple, trace["lines"].get(i, []))) for i in ids]
    codebook = sorted(set().union(*lines))
    positions = {v: j for j, v in enumerate(codebook)}
    r.update(
        lines=codebook,
        coverage=[sorted(positions[x] for x in s) for s in lines],
        trace_order=[lookup[v] for v in trace["order"] if v in lookup],
    )
    if not codebook or 2 * sum(map(bool, lines)) < len(ids):
        return save("insufficient trace")
    save("eligible")


def dump(path, r):
    with gzip.GzipFile(str(path), "wb", mtime=0) as f:
        f.write(json.dumps(r, separators=(",", ":")).encode())


def screen(root, folder, start, *subset):
    pairs = json.loads((folder / "pairs.json").read_text())
    raw = folder / "raw"
    raw.mkdir(exist_ok=True)
    deadline = float(start.read_text()) + 2400
    jobs = [
        (root, remote, p, raw, deadline)
        for remote, v in pairs.items()
        for p in v["pairs"]
    ]
    jobs.sort(key=lambda j: int(j[2]["case"].split(".")[-1]))
    with ProcessPoolExecutor(4) as pool:
        list(
            pool.map(observe, [j for j in jobs if not subset or j[2]["case"] in subset])
        )
    records = []
    for _, _, p, _, _ in jobs:
        with gzip.open(raw / (p["case"] + ".json.gz")) as f:
            records.append(json.load(f))
    dump(folder / "runs.json.gz", records)


if __name__ == "__main__":
    screen(*map(Path, sys.argv[1:4]), *sys.argv[4:])
