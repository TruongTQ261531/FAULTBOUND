"""Offline audit. Never replace a frozen observation or benchmark time."""

from collections import Counter
from contextlib import redirect_stdout
import csv, gzip, hashlib, io, json, subprocess, tempfile
from pathlib import Path
from f04c.verify import historical
from . import utility, diagnosis, benchmark
from .utility import ROOT

BASE = "6d32450008d3eaf1695578a1a762964684083004"


def old_evidence():
    historical()
    lines = (ROOT.parent / "F04_C/SHA256SUMS").read_text().splitlines()
    for line in lines:
        want, name = line.split(maxsplit=1)
        data = (
            subprocess.check_output(["git", "show", BASE + ":" + name])
            if name == "NEXT_ACTIONS.md"
            else Path(name).read_bytes()
        )
        assert hashlib.sha256(data).hexdigest() == want, name
    print("F04-C pins verified", len(lines))


def observations():
    pairs = {
        r["case"]: r
        for d in json.loads((ROOT / "pairs.json").read_text()).values()
        for r in d["pairs"]
    }
    with gzip.open(ROOT / "runs.json.gz") as f:
        runs = json.load(f)
    with (ROOT / "coverage.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(pairs) == 65 and len(rows) == len(runs) == 68
    assert sorted(r["case"] for r in runs if not r["secondary"]) == sorted(pairs)
    for r, row in zip(runs, rows):
        p = pairs[r["case"]]
        assert all(r[k] == p[k] for k in ("A", "B", "provenance"))
        assert all(
            r[k] == row[k] for k in ("case", "status", "phase", "project", "provenance")
        )
        assert (
            int(row["secondary"]) == r["secondary"]
            and int(row["strict"]) == r["strict"]
        )
        assert int(row["tests"]) == len(r.get("ids", []))
        h = p["digests"]
        assert h["AB"] == h["BA"] and len(set(h.values())) == 4
        assert (h["AB"] == p["prior_digest"]) == (p["provenance"] == "historical")
        if r["status"] == "eligible":
            utility.histories(r, 0)
            assert len(r["runs"]["AB"][0]["fail"]) == int(row["failures"])
    print("primary", Counter(r["status"] for r in runs if not r["secondary"]))
    closure = json.loads((ROOT / "closure.json").read_text())
    pins = {
        x["path"]: x
        for x in json.loads((ROOT.parent / "F04_C/join.json").read_text())
        if "lfs" in x
    }
    assert len(closure) == len(pins) == 88
    for r in closure:
        p = pins.pop(r["path"])
        assert r["expected"] == p["lfs"] and r["bytes"] == p["size"]
        if r["status"] == "eligible":
            assert r["actual"] == r["expected"] and r["bytes"] == r["previous"]
            assert r["extra"] == r["missing"] == 0 and r["failed"] < r["n"]
        else:
            assert r["status"] == "wrong size" and r["previous"] != r["bytes"]
    assert not pins
    print("Closure", Counter(r["status"] for r in closure))


def timings(tmp):
    answers = {}
    for folder, count in [(ROOT, 2754), (ROOT / "supplement", 2280)]:
        with (folder / "benchmark.csv").open() as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == count
        unique = set()
        for row in rows:
            for k, v in list(row.items()):
                if not v:
                    del row[k]
                elif k not in (
                    "family",
                    "case",
                    "task",
                    "method",
                    "status",
                    "cost",
                    "output",
                    "density",
                ):
                    row[k] = int(v)
            key = row["family"], row["case"], row["task"]
            assert (*key, row["method"]) not in unique
            unique.add((*key, row["method"]))
            if row["status"] == "exact":
                assert answers.setdefault(key, row["output"]) == row["output"]
        assert all(k[:3] in answers for k in unique)
        benchmark.write(tmp / "summary.csv", benchmark.summarize(rows))
        assert (folder / "bench_summary.csv").read_bytes() == (
            tmp / "summary.csv"
        ).read_bytes()
        print(
            folder, "paired outputs and summaries", Counter(r["status"] for r in rows)
        )


def intent():
    data = json.loads((ROOT / "intent.json").read_text())
    with (ROOT / "intent_review.csv").open() as f:
        reviewed = {r["patch_prefix"]: r["issue"] for r in csv.DictReader(f)}
    assert sorted(reviewed) == sorted(x[:7] for x in data["patches"])
    for sha, info in data["patches"].items():
        issue = reviewed[sha[:7]]
        if issue:
            assert not info["records"][issue]["pull"]
    with gzip.open(ROOT / "runs.json.gz") as f:
        expected = {
            r["case"]: [r["A"], r["B"]]
            for r in json.load(f)
            if r["status"] == "eligible"
            and r["provenance"] == "historical"
            and r["strict"]
            and not r["secondary"]
            and r["project"] not in ("pyflakes", "pycodestyle")
        }
    assert expected == data["cases"]
    eligible = [
        name
        for name, (a, b) in expected.items()
        if reviewed[a[:7]] and reviewed[b[:7]] and reviewed[a[:7]] != reviewed[b[:7]]
    ]
    with gzip.open(ROOT / "utility.csv.gz", "rt") as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if r["panel"] == "held-historical"
            and r["case"] in eligible
            and r["condition"] == "clean"
            and r["budget"] == "3"
            and r["timing"] == "0"
        ]
    print(
        "separate issue evidence",
        sum(map(bool, reviewed.values())),
        "of",
        len(reviewed),
        "patches",
        len(rows),
        "of",
        len(expected),
        "pairs",
    )
    print(
        "issue subset free, strict at three, wrong guesses",
        [sum(int(r[key]) != 0 for r in rows) for key in ("free", "win", "wrong_guess")],
    )


def main():
    if not __debug__:
        raise RuntimeError("enable Python assertions")
    old_evidence()
    observations()
    intent()
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        timings(tmp)
        utility.main(tmp)
        with redirect_stdout(io.StringIO()) as log:
            diagnosis.main(tmp / "minimum.json")
        assert log.getvalue() == (ROOT / "diagnosis.txt").read_text()
        for file in ["minimum.json", "effects.csv", "utility.csv.gz"]:
            assert (tmp / file).read_bytes() == (ROOT / file).read_bytes(), file
            print("byte-exact replay", file)


if __name__ == "__main__":
    main()
