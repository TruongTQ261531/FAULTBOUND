"""Offline scientific replay. The original timing samples are inputs."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
from . import evaluate, timed, star_audit

ROOT = Path("results/F04_C")
BASE = "e150622b4a5989e3c08f5111d6803c0bc2265791"


def historical():
    for file in ("ARTIFACTS.sha256", "results/F04_B/SHA256SUMS"):
        lines = Path(file).read_text().splitlines()
        for line in lines:
            expected, name = line.split(maxsplit=1)
            if name in ("NEXT_ACTIONS.md", "README.md"):
                data = subprocess.check_output(["git", "show", BASE + ":" + name])
            else:
                data = Path(name).read_bytes()
            assert sha256(data).hexdigest() == expected, name
        print(file, len(lines), "verified")


def replay():
    assert __debug__
    historical()
    star_audit.audit(ROOT)
    outputs = {}
    for folder in (ROOT, ROOT / "extra", ROOT / "assignment"):
        with (folder / "bench.csv").open() as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            if r["status"] == "censored":
                continue
            key = (r["cell"], r["task"], r["case"])
            assert outputs.setdefault(key, r["output"]) == r["output"], key
        print(
            folder,
            len(rows),
            "bench rows,",
            sum(r["status"] == "exact" for r in rows),
            "exact",
        )
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        evaluate.evaluate(
            *[
                json.loads((ROOT / name).read_bytes())
                for name in ("ids.json", "panel.json")
            ],
            out
        )
        (out / "join.json").write_bytes((ROOT / "join.json").read_bytes())
        timed.run(out)
        for name in (
            "cohort.csv",
            "paired.csv",
            "effects.csv",
            "policies.csv.gz",
            "policy_summary.csv",
            "timed.csv",
            "timed_summary.csv",
        ):
            assert (out / name).read_bytes() == (ROOT / name).read_bytes(), name
            print(name, "byte match")


if __name__ == "__main__":
    replay()
