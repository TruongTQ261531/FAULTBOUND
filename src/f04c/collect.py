"""Rebuild the intervention panel outside the checkout. Run only trusted releases."""

import ast
import concurrent.futures
import hashlib
import importlib.machinery
import io
import itertools
import json
import os
import random
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "results/F04_C"
TARGETS = {
    "jmespath": ["test_parser"],
    "semantic-version": [
        "test_base",
        "test_match",
        "test_npm",
        "test_parsing",
        "test_spec",
    ],
    "packaging": ["test_version", "test_specifiers"],
    "wcwidth": ["test_core", "test_ucslevel"],
}
DEV = "more-itertools"


def sha(x):
    return hashlib.sha256(x.encode()).hexdigest()


def sites(path, dev):
    swaps = (
        [("Lt", "GtE"), ("Gt", "LtE")]
        if dev
        else [
            ("Lt", "LtE"),
            ("Gt", "GtE"),
            ("Eq", "NotEq"),
            ("Is", "IsNot"),
            ("In", "NotIn"),
            ("And", "Or"),
        ]
    )
    swap = dict(swaps + [(b, a) for a, b in swaps])
    tree = ast.parse(path.read_bytes())
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            ops = node.ops
        elif isinstance(node, ast.BoolOp):
            ops = [node.op]
        else:
            continue
        for k, op in enumerate(ops):
            old = type(op).__name__
            if old in swap:
                key = f"{path}:{node.lineno}:{node.col_offset}:{k}:{old}:{swap[old]}"
                yield key, node, k, getattr(ast, swap[old])
    return tree


class Capture:
    def __init__(self):
        self.calls = {}
        self.bad = set()

    def pytest_runtest_logreport(self, report):
        name = report.nodeid
        if report.when == "call" and not report.skipped:
            if name in self.calls:
                self.bad.add(name)
            self.calls[name] = [int(report.failed), round(report.duration * 1e9)]
        elif not report.passed:
            self.bad.add(name)


def worker(package, changes):
    import pytest

    random.seed(40403)
    # pytest itself can import an installed packaging before the subject.
    module = package.replace("-", "_")
    for key in list(sys.modules):
        if key.split(".")[0] == module:
            del sys.modules[key]
    sys.path[:0] = [str(Path.cwd() / "src"), str(Path.cwd())]
    original = importlib.machinery.SourceFileLoader.get_code
    touched = set()

    def code(loader, name):
        path = Path(loader.path).resolve()
        if path.is_relative_to(Path.cwd()):
            path = path.relative_to(Path.cwd())
            if any(x.split(":")[0] == str(path) for x in changes):
                stream = sites(path, package == DEV)
                while True:
                    try:
                        key, node, k, new = next(stream)
                    except StopIteration as end:
                        return compile(end.value, str(path), "exec")
                    if key in changes:
                        touched.add(key)
                        if isinstance(node, ast.Compare):
                            node.ops[k] = new()
                        else:
                            node.op = new()
        return original(loader, name)

    importlib.machinery.SourceFileLoader.get_code = code
    plug = Capture()
    tests = ["tests/" + t + ".py" for t in TARGETS.get(package, [])] or ["tests"]
    status = pytest.main(
        [
            "-c",
            "/dev/null",
            "--rootdir=.",
            "-p",
            "no:cacheprovider",
            "-q",
            "--tb=no",
            "--disable-warnings",
            *tests,
        ],
        plugins=[plug],
    )
    path = (
        Path(sys.modules[module].__file__).resolve() if module in sys.modules else None
    )
    if status not in (0, 1) or not path or not path.is_relative_to(Path.cwd()):
        raise RuntimeError((status, path))
    print("\nREPORT", json.dumps([plug.calls, sorted(plug.bad), sorted(touched)]))


def replay(folder, project, changes):
    start = time.perf_counter_ns()
    env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONHASHSEED="0")
    env.pop("PYTHONPATH", None)
    try:
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(Path(__file__).resolve()),
                "worker",
                project,
                *changes,
            ],
            cwd=folder,
            env=env,
            timeout=15,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
    except subprocess.TimeoutExpired:
        return dict(error="timeout")
    elapsed = time.perf_counter_ns() - start
    if proc.returncode or b"\nREPORT " not in proc.stdout:
        if not changes:
            print(proc.stdout[-1800:], flush=True)
        return dict(error="process/collection", code=proc.returncode)
    calls, bad, loaded = json.loads(proc.stdout.rsplit(b"\nREPORT ", 1)[1])
    if set(changes) != set(loaded):
        return dict(error="site not imported")
    return dict(calls=calls, bad=bad, elapsed=elapsed)


def prepare(args):
    source, dest = args
    proj = source["package"]
    data = urllib.request.urlopen(source["url"], timeout=60).read()
    if hashlib.sha256(data).hexdigest() != source["sha256"]:
        raise ValueError(proj)
    with tarfile.open(fileobj=io.BytesIO(data)) as f:
        f.extractall(dest, filter="data")
    folder = next(dest.iterdir())
    os.chdir(folder)
    lib = Path("src") if Path("src").is_dir() else Path(".")
    paths = sorted((lib / proj.replace("-", "_")).rglob("*.py"))
    keys = sorted([s for p in paths for s, *_ in sites(p, proj == DEV)], key=sha)
    base = [replay(folder, proj, []) for _ in range(2)]
    ids = sorted(
        set.intersection(
            *[
                {i for i, (fail, _) in r["calls"].items() if not fail} - set(r["bad"])
                for r in base
            ]
        )
    )
    if not ids:
        raise ValueError(proj)
    print(proj, len(keys), len(ids), flush=True)
    return dict(
        project=proj,
        sites=keys[:30],
        available=len(keys),
        ids=list(map(sha, ids)),
        order=sorted(range(len(ids)), key=lambda i: sha("404C|" + ids[i])),
        baseline=[
            dict(
                ns=[r["calls"][i][1] for i in ids],
                elapsed=r["elapsed"],
                excluded=len(set(r["calls"]) | set(r["bad"])) - len(ids),
            )
            for r in base
        ],
    )


def panel(args):
    record, dest = args
    folder = next(dest.iterdir())
    proj = record["project"]
    ids = record["ids"]
    sites = record["sites"]

    def run(changes):
        report = replay(folder, proj, [sites[i] for i in changes])
        if "error" in report:
            return report
        calls = {
            sha(i): v for i, v in report["calls"].items() if i not in report["bad"]
        }
        if not calls.keys() >= set(ids):
            return dict(error="incomplete")
        return dict(
            kill=[k for k, i in enumerate(ids) if calls[i][0]],
            ns=[calls[i][1] for i in ids],
            elapsed=report["elapsed"],
        )

    seen = set()
    single = {}
    audit = []
    for i in range(len(sites)):
        row = run([i])
        kills = tuple(row.get("kill", []))
        reason = row.get("error", "empty")
        if kills:
            reason = "duplicate" if kills in seen else "all"
            if kills not in seen and len(kills) < len(ids):
                second = run([i])
                reason = second.get("error", "unstable")
                if second.get("kill") == list(kills):
                    single[i] = [row, second]
                    seen.add(kills)
                    reason = "kept"
        audit.append([i, reason, kills])
    pairs = []
    trials = []
    for i, j in itertools.combinations(single, 2):
        x, y = [set(single[h][0]["kill"]) for h in (i, j)]
        target = sorted(x | y)
        if x & y:
            status = "overlap"
        elif not 3 <= len(target) <= 6 or len(target) == len(ids):
            status = "size"
        else:
            runs = []
            for _ in range(3):
                r = run([i, j])
                if r.get("kill") != target:
                    status = r.get("error", "interaction")
                    break
                runs.append(r)
            else:
                pairs.append(dict(sites=[i, j], runs=runs))
                status = "kept"
        trials.append([i, j, status])
        if len(pairs) == 12:
            break
    print(proj, len(single), len(pairs), flush=True)
    return dict(project=proj, single=single, audit=audit, trials=trials, pairs=pairs)


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        worker(sys.argv[2], sys.argv[3:])
    else:
        out = Path(sys.argv[1]).resolve()
        out.mkdir(parents=True, exist_ok=True)
        sources = json.loads((ROOT / "sources.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            dirs = [Path(tmp) / s["package"] for s in sources]
            for name, fn, inputs in [("ids", prepare, sources), ("panel", panel, None)]:
                with concurrent.futures.ProcessPoolExecutor(3) as pool:
                    rows = list(pool.map(fn, zip(inputs or frozen, dirs)))
                (out / (name + ".json")).write_text(
                    json.dumps(rows, separators=(",", ":")) + "\n"
                )
                if name == "ids":
                    frozen = rows
