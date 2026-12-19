"""One environment-only pass over setup failures. No ranking data used."""

import gzip, json, os, subprocess, sys, tempfile
from pathlib import Path

# Installation issues identified from collection errors and upstream build files.
PROFILES = {
    "python-dotenv": "mock and IPython modules for older test paths",
    "flask": "legacy Jinja2, Werkzeug, itsdangerous and Click APIs",
    "werkzeug": "ephemeral-port-reserve, xprocess and test dependencies",
    "markdown": "PyYAML testing dependency",
    "pyparsing": "railroad-diagrams",
    "humanize": "SCM-generated package version or distribution metadata",
    "yarl": "declared pure Python mode and in-tree PEP 517 backend path",
}


def metadata(repo, commit):
    from setuptools_scm import get_version

    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(
            ["git", "clone", "--quiet", "--no-checkout", "--shared", str(repo), folder],
            check=True,
            timeout=30,
        )
        subprocess.run(
            ["git", "-C", folder, "checkout", "-q", "--detach", commit],
            check=True,
            timeout=30,
        )
        return get_version(root=folder, local_scheme="no-local-version")


def provision(project, path, commit, env):
    if project == "yarl":
        env["YARL_NO_EXTENSIONS"] = "1"
        env["PYTHONPATH"] += ":" + str(path / "packaging")
    if project != "humanize":
        return
    from setuptools import Distribution
    from setuptools_scm import dump_version

    version = json.loads(os.environ["F05_SCM"])[commit]
    target = "src/humanize/_version.py"
    config = path / "pyproject.toml"
    if config.is_file() and target in config.read_text():
        assert not (path / target).exists()
        dump_version(root=path, version=version, write_to=target)
    meta = path / f"humanize-{version}.dist-info"
    meta.mkdir()
    with (meta / "METADATA").open("w") as f:
        Distribution(dict(name="humanize", version=version)).metadata.write_pkg_file(f)


def repair(root, folder, start):
    from .screen import screen

    with gzip.open(folder / "runs.json.gz") as f:
        initial = json.load(f)
    retry = [
        r
        for r in initial
        if r["project"] in PROFILES
        and r["phase"] == "fixed"
        and r["status"] == "collection/process"
    ]
    info = [
        dict(
            case=r["case"],
            phase=r["phase"],
            status=r["status"],
            attempts=r["attempts"],
            profile=PROFILES[r["project"]],
        )
        for r in retry
    ]
    versions = {
        c: metadata(root / "humanize", c)
        for c in sorted({r["B"] for r in retry if r["project"] == "humanize"})
    }
    (folder / "setup.json").write_text(
        json.dumps(dict(corrections=info, versions=versions), indent=2) + "\n"
    )
    os.environ["F05_SCM"] = json.dumps(versions)
    if retry:
        screen(root, folder, start, *(r["case"] for r in retry))


if __name__ == "__main__":
    repair(*map(Path, sys.argv[1:]))
