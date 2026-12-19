"""Online collection. Each subprocess works in a fresh pinned export."""

import hashlib, json, os, signal, subprocess, sys, tempfile, time
from pathlib import Path
from f04d import history as h

DATA = Path("results/F05")
PYTEST_LIMIT = 30
COV_LIMIT = 60


def sha(data):
    return hashlib.sha256(data.encode()).hexdigest()


def execute(repo, p, mode, trace=False):
    code, tests, module = h.LAYOUT[repo.name]
    if repo.name == "pycodestyle":
        tests = "tests"
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)
        h.extract(repo, p["B"], path)
        if mode != "fixed":
            for tag in mode:
                assert h.apply(path, h.patch(repo, p[tag]))
        assert h.digest(path, repo) == p["digests"][mode]
        env = dict(
            PATH=str(Path(sys.executable).parent) + ":/usr/bin:/bin",
            HOME=folder,
            LANG="C.UTF-8",
            TZ="UTC",
            PYTHONHASHSEED="0",
            PYTHONDONTWRITEBYTECODE="1",
            PYTHONPATH=folder + "/src:" + folder,
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        )
        if "F05_SCM" in os.environ:
            from .repair import provision

            provision(repo.name, path, p["B"], env)
        cmd = [
            sys.executable,
            "-B",
            str(Path(__file__).with_name("worker.py").resolve()),
            code,
            tests,
            module,
            "trace" if trace else "plain",
        ]
        start = time.monotonic_ns()
        proc = subprocess.Popen(
            cmd,
            env=env,
            cwd=folder,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            raw = proc.communicate(timeout=COV_LIMIT if trace else PYTEST_LIMIT)[0]
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.communicate()
            return dict(error="timeout", elapsed=time.monotonic_ns() - start)
        elapsed = time.monotonic_ns() - start
        if proc.returncode or b"\nF05_RESULT " not in raw:
            print(repo.name, p["case"], mode, raw[-1200:], flush=True)
            return dict(error="collection/process", elapsed=elapsed)
        result = json.loads(raw.rsplit(b"\nF05_RESULT ", 1)[1])
        result["elapsed"] = elapsed
        return result


def pilot(root, out):
    pairs = json.loads(Path("results/F04_D/pairs.json").read_text())
    rows = []
    for name in ("pyflakes", "pycodestyle"):
        for p in pairs[name]["pairs"][:2]:
            plain1, plain2, trace = [
                execute(root / name, p, "fixed", v) for v in (False, False, True)
            ]
            runs = [plain1, plain2, trace]
            row = dict(
                case=p["case"],
                commit=p["B"],
                elapsed_ns=[v["elapsed"] for v in runs],
                errors=[v.get("error") for v in runs],
            )
            if not any(row["errors"]):
                ids = sorted(
                    set.intersection(
                        *[
                            {k for k, v in r["calls"].items() if not v[0]}
                            for r in runs[:2]
                        ]
                    )
                )
                row.update(
                    collected=[len(r["order"]) for r in runs],
                    stable_ids=all(
                        set(x["order"]) == set(plain1["order"]) for x in runs
                    ),
                    stable_order=all(x["order"] == plain1["order"] for x in runs),
                    retained=len(ids),
                    traced_pass=sum(
                        i in trace["calls"] and not trace["calls"][i][0] for i in ids
                    ),
                    nonempty=sum(bool(trace["lines"].get(i)) for i in ids),
                    distinct_lines=len(
                        {tuple(t) for i in ids for t in trace["lines"].get(i, [])}
                    ),
                    positive_cost=sum(
                        plain1["calls"][i][1] + plain2["calls"][i][1] > 0 for i in ids
                    ),
                )
            rows.append(row)
            print(row, flush=True)
            out.write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    pilot(*map(Path, sys.argv[1:]))
