"""Cross-source timed join. Keep derived data only."""

import csv
import hashlib
import io
import json
import sys
import tarfile
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from f04b.core import midpoint

SRC = "cpg-fault-localisation/d4j_multi_sfl"
REV = "1fbbd864811f9fcbfa319b6b9b01461b7722faca"
RAW = "https://raw.githubusercontent.com/"
LABEL = "coinse/Defects4J-multifault/1c7e7b1615eb5ed4b2b20a43173bdc3c8caa05a1/multiple_faults/"
LIMIT = 32 * 1024**2


def get(url):
    with urllib.request.urlopen(url, timeout=45) as f:
        d = f.read(LIMIT + 1)
    if len(d) > LIMIT:
        raise ValueError("size")
    return d


def join(raw, labels):
    times = {}
    failures = set()
    for row in csv.DictReader(io.StringIO(raw.decode())):
        name = row["name"].replace("#", ".")
        if not name or name in times:
            return "id", {}
        times[name] = int(row["runtime"])
        if times[name] < 0:
            return "time", {}
        if row["outcome"] == "FAIL":
            failures.add(name)
        elif row["outcome"] != "PASS":
            return "verdict", {}
    counts = dict(
        n=len(times),
        failed=len(failures),
        extra=len(failures - labels.keys()),
        missing=len(labels.keys() - failures),
    )
    if not sum(times.values()) or len(times) == len(failures):
        return "time_or_no_pass", counts
    if failures != labels.keys():
        return "mismatch", counts
    ids = sorted(failures)
    a, D = midpoint(sorted(times), times, ids)
    b, _ = midpoint(
        sorted(times, key=lambda x: hashlib.sha256(("404C|" + x).encode()).digest()),
        times,
        ids,
    )
    return "eligible", dict(counts, a=a, b=b, D=D, z=[labels[i] for i in ids])


def process(args):
    path, blob, labels, folder = args
    rec = dict(path=path)
    try:
        archive = folder / Path(path).name
        data = (
            archive.read_bytes()
            if archive.exists()
            else get(f"{RAW}{SRC}/{REV}/{path}")
        )
        if (
            hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
            != blob
        ):
            raise ValueError("Git blob")
        if not archive.exists():
            archive.write_bytes(data)
        if data.startswith(b"version https://git-lfs"):
            oid, size = data.decode().splitlines()[1:3]
            rec.update(lfs=oid.split(":")[1], size=int(size.split()[1]))
            if rec["size"] > LIMIT:
                return dict(rec, status="oversize")
            data = get(f"https://media.githubusercontent.com/media/{SRC}/{REV}/{path}")
            if (
                len(data) != rec["size"]
                or hashlib.sha256(data).hexdigest() != rec["lfs"]
            ):
                raise ValueError("LFS")
        rec["sha256"] = hashlib.sha256(data).hexdigest()
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:bz2") as ar:
            entries = [
                ar.extractfile(m).read()
                for m in ar
                if m.isfile() and m.name.endswith("/tests.csv")
            ]
        if len(entries) != 1:
            return dict(rec, status="table")
        status, values = join(entries[0], labels)
        return dict(rec, status=status, **values)
    except (OSError, ValueError, tarfile.TarError) as exc:
        return dict(rec, status=type(exc).__name__, reason=str(exc))


def main(cache, out):
    cache.mkdir(exist_ok=True, parents=True)
    out.mkdir(exist_ok=True, parents=True)
    tree = json.loads(
        get(f"https://api.github.com/repos/{SRC}/git/trees/{REV}?recursive=1")
    )
    assert not tree["truncated"] and tree["sha"] == REV
    blobs = {
        x["path"]: x["sha"] for x in tree["tree"] if x["path"].endswith(".tar.bz2")
    }
    history = json.loads(Path("results/F04_B/transplant.json").read_text())
    records = []
    with ProcessPoolExecutor(3) as pool:
        for project in ("Chart", "Lang", "Math", "Time", "Closure"):
            raw = get(RAW + LABEL + project + ".json")
            assert hashlib.sha256(raw).hexdigest() == history[project]["sha256"]
            jobs = []
            seen = set()
            for v, groups in sorted(
                json.loads(raw).items(), key=lambda item: int(item[0])
            ):
                p = project.lower()
                path = f"{p}/{p}_{v}.tar.bz2"
                if path not in blobs:
                    records.append(dict(path=path, status="absent"))
                    continue
                labels = {name: k for k, g in enumerate(groups.values()) for name in g}
                if (
                    len(groups) < 2
                    or not all(groups.values())
                    or not all(labels)
                    or len(labels) != sum(map(len, groups.values()))
                ):
                    records.append(dict(path=path, status="groups"))
                    continue
                identity = tuple(sorted(tuple(sorted(g)) for g in groups.values()))
                jobs.append(
                    (identity, pool.submit(process, (path, blobs[path], labels, cache)))
                )
            for identity, job in jobs:
                rec = job.result()
                if rec["status"] == "eligible":
                    if identity in seen:
                        rec["status"] = "duplicate"
                    seen.add(identity)
                records.append(rec)
            print(project, len(jobs), len(seen), flush=True)
            (out / "join.json").write_text(json.dumps(records, indent=1) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
