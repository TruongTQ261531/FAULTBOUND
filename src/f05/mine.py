"""Isolated mining processes extend F04-D's in-memory layout only."""

import json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from f04d import history as h
from .collect import DATA


def config():
    return json.loads((DATA / "projects.json").read_text())


def child(root, remote):
    source = config()[remote]
    repo = h.ensure(root, remote, source["head"])
    h.LAYOUT[repo.name] = source["layout"]
    assert h.git(repo, "cat-file", "-t", source["head"]).strip() == b"commit"
    print(json.dumps(h.mine(repo, source["head"])))


def mine(root, out):
    root.mkdir(exist_ok=True, parents=True)

    def task(remote):
        try:
            res = subprocess.run(
                [sys.executable, "-m", "f05.mine", "one", str(root), remote],
                timeout=240,
                stdout=subprocess.PIPE,
                check=True,
            )
            row = json.loads(res.stdout)
        except subprocess.TimeoutExpired:
            row = dict(error="acquisition timeout", pairs=[])
        except subprocess.CalledProcessError:
            row = dict(error="acquisition or mining failed", pairs=[])
        print(
            remote,
            row.get("error"),
            row.get("commits"),
            row.get("candidates"),
            len(row["pairs"]),
            flush=True,
        )
        return row

    with ThreadPoolExecutor(4) as pool:
        records = dict(zip(config(), pool.map(task, config())))
    out.write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "one":
        child(Path(sys.argv[2]), sys.argv[3])
    else:
        mine(*map(Path, sys.argv[1:]))
