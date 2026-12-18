"""Run the frozen repair contrasts on temporary exports from local mirrors."""

import hashlib
import json
import os
import re
import signal
import subprocess as sp
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from history import DATA, LAYOUT, ensure, git, extract, digest, patch, apply


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


class Reports:
    def __init__(self):
        self.tests = set()
        self.calls = {}
        self.bad = set()

    def pytest_collection_finish(self, session):
        self.tests.update(t.nodeid for t in session.items)

    def pytest_runtest_logreport(self, report):
        k = report.nodeid
        if report.when == "call" and not report.skipped:
            if k in self.calls:
                self.bad.add(k)
            self.calls[k] = [int(report.failed), round(report.duration * 10**9)]
        elif not report.passed:
            self.bad.add(k)


def worker(name):
    import pytest

    _, tests, mod = LAYOUT[name]
    if name == "pycodestyle":
        tests = "tests"  # testing/ holds the changed fixtures
    plug = Reports()
    extra = []
    if name == "marshmallow" and Path("tests/mypy_test_cases").is_dir():
        # Follow the snapshot's own exclusion of non-executable mypy inputs.
        assert "tests/mypy_test_cases" in Path("pyproject.toml").read_text()
        extra = ["--ignore=tests/mypy_test_cases"]
    if name == "click" and os.environ.get("D_CLICK_DEFAULT") == "1":
        assert "not stress" in Path("pyproject.toml").read_text()
        extra = ["-m", "not stress"]
    rc = pytest.main(
        [
            "-c",
            "/dev/null",
            "--rootdir=.",
            "-p",
            "no:cacheprovider",
            "--tb=short",
            "-q",
            "--disable-warnings",
            *extra,
            tests,
        ],
        plugins=[plug],
    )
    if rc not in [0, 1] or not plug.tests or mod not in sys.modules:
        raise RuntimeError((rc, mod))
    if not Path(sys.modules[mod].__file__).resolve().is_relative_to(Path.cwd()):
        raise RuntimeError("wrong origin")
    print(
        "\nEND_RESULT", json.dumps([sorted(plug.tests), plug.calls, sorted(plug.bad)])
    )


def run(repo, p, variant):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        extract(repo, p["B"], path)
        if variant != "fixed":
            for letter in variant:
                assert apply(path, patch(repo, p[letter]))
        assert digest(path, repo) == p["digests"][variant]
        env = dict(
            PATH=str(Path(sys.executable).parent) + ":/usr/bin:/bin",
            HOME=tmp,
            LANG="C.UTF-8",
            D_CLICK_DEFAULT=os.environ.get("D_CLICK_DEFAULT", "0"),
            TZ="UTC",
            PYTHONHASHSEED="0",
            PYTHONDONTWRITEBYTECODE="1",
            PYTHONPATH=f"{tmp}/src:{tmp}",
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        )
        start = time.monotonic_ns()
        proc = sp.Popen(
            [sys.executable, "-B", str(Path(__file__).resolve()), "worker", repo.name],
            cwd=path,
            env=env,
            stdout=sp.PIPE,
            stderr=sp.STDOUT,
            start_new_session=True,
        )
        try:
            output = proc.communicate(timeout=30)[0]
        except sp.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.communicate()
            return dict(error="timeout")
        elapsed = time.monotonic_ns() - start
        if proc.returncode or b"\nEND_RESULT " not in output:
            print(p["case"], variant, output[-1600:], flush=True)
            return dict(error="collection/process", rc=proc.returncode)
        names, calls, bad = json.loads(output.rsplit(b"\nEND_RESULT ", 1)[1])
        return dict(
            names=names,
            calls={i: v for i, v in calls.items() if i not in bad},
            elapsed=elapsed,
        )


def explicit(subject):
    return bool(
        re.search(r"\b(fix|fixes|fixed|bug|bugs|regression)\b", subject, re.I)
        and not re.match(r"(add|chore|feature|\[)", subject, re.I)
    )


def recover(args):
    repo, p, out = args
    file = out / (p["case"] + ".json")
    if file.exists():
        return
    rec = {k: p[k] for k in ("case", "provenance", "A", "B")}
    subjects = [
        git(repo, "show", "-s", "--format=%s", p[k]).decode().strip()
        for k in ("A", "B")
    ]
    rec.update(
        strict=all(map(explicit, subjects)), project=repo.name, subjects=subjects
    )

    def save(reason):
        rec["status"] = reason
        print(p["case"], reason, flush=True)
        file.write_text(json.dumps(rec, separators=(",", ":")) + "\n")

    runs = {}
    for mode in ("fixed", "A", "B", "AB"):
        rec["phase"] = mode
        raw = [run(repo, p, mode) for _ in range(2)]
        if any("error" in x for x in raw):
            return save(next(x["error"] for x in raw if "error" in x))
        if mode == "fixed":
            ids = sorted(
                set.intersection(
                    *[
                        {i for i, (fail, _) in x["calls"].items() if not fail}
                        for x in raw
                    ]
                )
            )
            rec.update(
                ids=list(map(sha, ids)),
                hash_order=sorted(range(len(ids)), key=lambda i: sha("F04D|" + ids[i])),
                collected=[len(x["names"]) for x in raw],
                runs=runs,
            )
            if not ids:
                return save("empty")
        if any(not x["calls"].keys() >= set(ids) for x in raw):
            return save("incomplete")
        vals = [
            dict(
                ns=[x["calls"][i][1] for i in ids],
                fail=[j for j, i in enumerate(ids) if x["calls"][i][0]],
                elapsed=x["elapsed"],
            )
            for x in raw
        ]
        runs[mode] = vals
        if vals[0]["fail"] != vals[1]["fail"]:
            return save("unstable")
    a, b, j = [set(runs[k][0]["fail"]) for k in ("A", "B", "AB")]
    if not a or not b:
        return save("no single signal")
    if a & b:
        return save("shared trigger")
    if a | b != j:
        return save("interaction")
    if len(j) == len(ids):
        return save("no pass")
    return save("eligible")


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        worker(sys.argv[2])
    else:
        root, out = map(Path, sys.argv[1:3])
        out.mkdir(exist_ok=True, parents=True)
        jobs = []
        pairs = json.loads((DATA / "pairs.json").read_text())
        for remote, head in json.loads((DATA / "histories.json").read_text()).items():
            if len(sys.argv) > 3 and remote.split("/")[-1] not in sys.argv[3:]:
                continue
            repo = ensure(root.resolve(), remote, head)
            for p in pairs[repo.name]["pairs"]:
                if os.environ.get("D_CLICK_DEFAULT") == "1" and p["case"] not in (
                    "click.0",
                    "click.1",
                    "click.2",
                ):
                    continue
                jobs.append((repo, p, out))
        with ProcessPoolExecutor(3) as pool:
            list(pool.map(recover, jobs))
