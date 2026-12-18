"""Select only byte-identical historical public blobs for F04-C LFS pins."""

import csv, hashlib, io, json, sys, tarfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import urllib.request as u
from f04c.transplant import join, RAW, LABEL, SRC, REV

API = "https://api.github.com/repos/" + SRC + "/"
HISTORY = "e896284573a93390a8a17c7a5118bf60d893718d"


def get(link):
    with u.urlopen(link, timeout=75) as r:
        return r.read()


def recover(out):
    expected = {
        r["path"]: r
        for r in json.loads(Path("results/F04_C/join.json").read_text())
        if "lfs" in r
    }
    assert len(expected) == 88
    trigger = get(RAW + LABEL + "Closure.json")
    assert (
        hashlib.sha256(trigger).hexdigest()
        == json.loads(Path("results/F04_B/transplant.json").read_text())["Closure"][
            "sha256"
        ]
    )
    versions = json.loads(trigger)
    tree = json.loads(get(API + "git/trees/" + HISTORY + "?recursive=1"))
    assert not tree["truncated"]
    entries = {t["path"]: t for t in tree["tree"] if t["type"] == "blob"}

    def check(item):
        key, r = item
        v = key.split("_")[-1].split(".")[0]
        old = entries.get(key)
        row = dict(
            path=key, version=v, expected=r["lfs"], bytes=r["size"], revision=HISTORY
        )
        if not old:
            return dict(row, status="missing")
        row.update(blob=old["sha"], previous=old["size"])
        if old["size"] != r["size"]:
            return dict(row, status="wrong size")
        raw = get(RAW + SRC + "/" + HISTORY + "/" + key)
        assert (
            hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            == old["sha"]
        )
        row["actual"] = hashlib.sha256(raw).hexdigest()
        if row["actual"] != r["lfs"]:
            return dict(row, status="hash mismatch")
        groups = versions[v]
        labels = {name: k for k, g in enumerate(groups.values()) for name in g}
        if (
            len(groups) < 2
            or not all(groups.values())
            or len(labels) != sum(map(len, groups.values()))
        ):
            return dict(row, status="groups")
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:bz2") as f:
            tables = [
                f.extractfile(m).read()
                for m in f
                if m.isfile() and m.name.endswith("/tests.csv")
            ]
        if len(tables) != 1:
            return dict(row, status="table")
        status, values = join(tables[0], labels)
        print(key, status, flush=True)
        return dict(row, status=status, **values)

    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(check, expected.items()))
    seen = set()
    for r in sorted(rows, key=lambda x: int(x["version"])):
        if r["status"] == "eligible":
            identity = tuple(
                sorted(tuple(sorted(g)) for g in versions[r["version"]].values())
            )
            if identity in seen:
                r["status"] = "duplicate"
            seen.add(identity)
    out.write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    recover(Path(sys.argv[1]))
