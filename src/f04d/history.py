"""Mine committed production patches. Upstream working trees are never modified."""

import collections
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess as sp
import sys
import tarfile
import tempfile

DATA = Path(__file__).resolve().parents[2] / "results/F04_D"
LAYOUT = {
    "click": ("src/click", "tests", "click"),
    "jinja": ("src/jinja2", "tests", "jinja2"),
    "marshmallow": ("src/marshmallow", "tests", "marshmallow"),
    "sqlparse": ("sqlparse", "tests", "sqlparse"),
    "pyflakes": ("pyflakes", "pyflakes/test", "pyflakes"),
    "pycodestyle": ("pycodestyle.py", "testing", "pycodestyle"),
    "python-semver": ("src/semver", "tests", "semver"),
}
FIX = re.compile(
    r"\b(fix(?:ed|es|ing)?|bug|broke[n]?|regression|incorrect\w*|wrong|crash\w*|avoid|prevent|handle|fails?|error|exception)\b",
    re.I,
)
EXCLUDE = re.compile(
    r"\b(security|CVE|ReDoS|dos|denial|exhaustion|performance|quadratic|XSS|vulnerability|GHSA|sandbox|overflow|infinite|hangs?)\b",
    re.I,
)


def git(repo, *args):
    return sp.check_output(["git", "-C", str(repo), *args])


def ensure(root, remote, head):
    repo = root / remote.split("/")[-1]
    if not repo.exists():
        sp.run(
            [
                "git",
                "clone",
                "--no-checkout",
                "--single-branch",
                "https://github.com/" + remote + ".git",
                str(repo),
            ],
            check=True,
        )
    assert git(repo, "rev-parse", head).decode().strip() == head
    return repo


def production(repo):
    code, tests, _ = LAYOUT[repo.name]
    return [
        code if code.endswith(".py") else code + "/*.py",
        ":(exclude)" + tests + "/*",
    ]


def patch(repo, sha):
    return git(
        repo,
        "diff",
        "--no-ext-diff",
        "--binary",
        sha + "^1",
        sha,
        "--",
        *production(repo)
    )


def extract(repo, sha, folder):
    raw = git(repo, "archive", "--format=tar", sha)
    with tarfile.open(fileobj=io.BytesIO(raw)) as t:
        t.extractall(folder, filter="data")


def apply(folder, change):
    return (
        sp.run(
            ["git", "apply", "--reverse", "--whitespace=nowarn", "-"],
            cwd=folder,
            input=change,
            stdout=sp.PIPE,
            stderr=sp.PIPE,
        ).returncode
        == 0
    )


def digest(folder, repo):
    code, test, _ = LAYOUT[repo.name]
    src = folder / code
    paths = [src] if src.is_file() else sorted(src.rglob("*.py"))
    h = hashlib.sha256()
    for path in paths:
        if not path.is_relative_to(folder / test):
            h.update(path.relative_to(folder).as_posix().encode() + b"\0")
            h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


def screen(repo, a, b):
    patches = {"A": patch(repo, a), "B": patch(repo, b)}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        digests = {}
        for seq in ("AB", "BA"):
            folder = path / seq
            extract(repo, b, folder)
            digests["fixed"] = digest(folder, repo)
            for j, c in enumerate(seq):
                if not apply(folder, patches[c]):
                    return None
                digests[seq[: j + 1]] = digest(folder, repo)
        if digests["AB"] != digests["BA"] or len(set(digests.values())) != 4:
            return None
        extract(repo, a + "^1", path / "prior")
        source = digest(path / "prior", repo)
        return dict(
            A=a,
            B=b,
            prior=git(repo, "rev-parse", a + "^1").decode().strip(),
            prior_digest=source,
            digests=digests,
            provenance="historical" if source == digests["AB"] else "reconstructed",
        )


def mine(repo, head):
    history = (
        git(
            repo,
            "log",
            "--first-parent",
            "--format=%H",
            "--since=2019-01-01T00:00:00Z",
            "-300",
            head,
            "--",
            *production(repo)
        )
        .decode()
        .splitlines()
    )
    candidates = {}
    counts = collections.Counter()
    for i, sha in enumerate(history):
        msg = git(repo, "show", "-s", "--format=%B", sha).decode(errors="replace")
        if EXCLUDE.search(msg) or not FIX.search(msg):
            counts["message"] += 1
            continue
        files = (
            git(
                repo, "diff", "--name-only", sha + "^1", sha, "--", LAYOUT[repo.name][1]
            )
            .decode()
            .splitlines()
        )
        if not any(f.endswith(".py") for f in files):
            counts["no_test_change"] += 1
            continue
        delta = (
            git(repo, "diff", "--numstat", sha + "^1", sha, "--", *production(repo))
            .decode()
            .splitlines()
        )
        if not delta or sum(int(v) for line in delta for v in line.split()[:2]) > 300:
            counts["size"] += 1
            continue
        candidates[i] = sha
    pairs = []
    for gap in range(1, 11):
        for i, b in candidates.items():
            if i + gap not in candidates:
                continue
            a = candidates[i + gap]
            case = screen(repo, a, b)
            if case is None:
                counts["noncommuting"] += 1
                continue
            pairs.append(dict(case=repo.name + "." + str(len(pairs)), gap=gap, **case))
            if len(pairs) == 10:
                break
        if len(pairs) == 10:
            break
    return dict(
        commits=len(history), candidates=len(candidates), excluded=counts, pairs=pairs
    )


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    root.mkdir(exist_ok=True, parents=True)
    result = {}
    for remote, head in json.loads((DATA / "histories.json").read_text()).items():
        repo = ensure(root, remote, head)
        r = mine(repo, head)
        print(
            repo.name,
            r["commits"],
            r["candidates"],
            len(r["pairs"]),
            collections.Counter(p["provenance"] for p in r["pairs"]),
            flush=True,
        )
        result[repo.name] = r
    out.write_text(json.dumps(result, indent=2) + "\n")
