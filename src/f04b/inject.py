"""Run only with /usr/bin/python3.13 -I -B. Store upstream files outside git."""

import ast, collections, hashlib, importlib.util, itertools, json, resource
import subprocess, sys, unittest
from pathlib import Path

PIN = "6cb20a219a860eaf687b2d968b41c480c7461909"
MODULES = "colorsys textwrap fractions calendar ipaddress difflib fnmatch".split()
FLIP = {ast.Eq: ast.NotEq, ast.Lt: ast.GtE, ast.Gt: ast.LtE}
FLIP.update({v: k for k, v in FLIP.items()})


def syntax(path):
    tree = ast.parse(path.read_text())
    sites = sorted(
        (
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.Compare) and len(n.ops) == 1 and type(n.ops[0]) in FLIP
        ),
        key=lambda n: (n.lineno, n.col_offset),
    )[:16]
    return tree, sites


class Result(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.runs = {}

    def startTest(self, test):
        super().startTest(test)
        assert test.id() not in self.runs
        self.runs[test.id()] = "fail"

    def addSuccess(self, test):
        self.runs[test.id()] = "pass"

    def addSkip(self, test, reason):
        self.runs[test.id()] = "skip"


def worker(module, *changes):
    resource.setrlimit(resource.RLIMIT_AS, (700000000, 700000000))
    for name in (module, "test_" + module):
        p = Path(name + ".py")
        tree, sites = syntax(p)
        if name == module:
            for i in changes:
                node = sites[int(i)]
                node.ops[0] = FLIP[type(node.ops[0])]()
        spec = importlib.util.spec_from_file_location(name, p)
        obj = importlib.util.module_from_spec(spec)
        sys.modules[name] = obj
        exec(compile(tree, str(p), "exec"), obj.__dict__)
    res = Result()
    unittest.defaultTestLoader.loadTestsFromModule(obj).run(res)
    print(json.dumps(res.runs, sort_keys=True))


def gather(module, folder):
    out = dict(module=module, source={}, cases=[], counts={})
    counts = collections.Counter()

    def run(*ids):
        try:
            p = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    str(Path(__file__).resolve()),
                    "worker",
                    module,
                    *map(str, ids),
                ],
                cwd=folder,
                capture_output=True,
                timeout=15,
            )
            if p.returncode:
                counts["load_or_process_error"] += 1
                print(module, ids, p.stderr[-160:], flush=True)
                return {}
            return json.loads(p.stdout)
        except (subprocess.TimeoutExpired, ValueError):
            counts["timeout_or_invalid_output"] += 1
            return {}

    for prefix in ("", "test/test_"):
        url = (
            "https://raw.githubusercontent.com/python/cpython/"
            + PIN
            + "/Lib/"
            + prefix
            + module
            + ".py"
        )
        f = folder / url.split("/")[-1]
        if not f.exists():
            buf = subprocess.check_output(["curl", "-fsSL", "--max-time", "60", url])
            f.write_bytes(buf)
        out["source"][f.name] = hashlib.sha256(f.read_bytes()).hexdigest()
    _, sites = syntax(folder / (module + ".py"))
    out["sites"] = [(x.lineno, x.col_offset, type(x.ops[0]).__name__) for x in sites]
    one = run()
    two = run()
    valid = {k for k, v in one.items() if v == two.get(k) == "pass"}
    out.update(stable=len(valid), not_stable=len(set(one) | set(two)) - len(valid))

    def failed(*ids):
        res = run(*ids)
        if not all(res.get(k) in ("pass", "fail") for k in valid):
            counts["incomplete"] += 1
            return None
        return {k for k in valid if res[k] == "fail"}

    kills = {}
    if valid:
        for i in range(len(sites)):
            f = failed(i)
            if f is None:
                continue
            if not f:
                counts["empty"] += 1
            elif f in kills.values():
                counts["duplicate"] += 1
            else:
                kills[i] = f
        counts["distinct_nonempty"] = len(kills)
        pairs = [
            (i, j)
            for i, j in itertools.combinations(kills, 2)
            if kills[i].isdisjoint(kills[j])
        ]
        counts["disjoint_candidates"] = len(pairs)
        for i, j in pairs[:8]:
            union = kills[i] | kills[j]
            if failed(i, j) != union or failed(i, j) != union:
                counts["joint_rejected"] += 1
                continue
            out["cases"].append(
                dict(
                    sites=[i, j],
                    tests={
                        t: (i if t in kills[i] else j if t in kills[j] else None)
                        for t in sorted(valid)
                    },
                )
            )
    out["counts"] = dict(counts)
    return out


if __name__ == "__main__":
    assert sys.version_info[:3] == (3, 13, 5) and __debug__
    if sys.argv[1] == "worker":
        worker(*sys.argv[2:])
    else:
        import concurrent.futures

        folder = Path(sys.argv[1]).resolve()
        folder.mkdir(exist_ok=True, parents=True)
        with concurrent.futures.ProcessPoolExecutor(3) as ex:
            for r in ex.map(gather, MODULES, itertools.repeat(folder)):
                (folder / (r["module"] + ".json")).write_text(json.dumps(r))
                print(
                    r["module"], r["stable"], r["counts"], len(r["cases"]), flush=True
                )
