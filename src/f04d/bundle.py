"""Archive observed costs and hashed test IDs without upstream code or logs."""

import json, gzip, sys
from pathlib import Path
from .history import DATA
from .benchmark import write


def package(primary, extra, out):
    records = []
    rows = []
    for info in json.loads((DATA / "pairs.json").read_bytes()).values():
        for p in info["pairs"]:
            for folder in (
                [primary, extra]
                if (extra / (p["case"] + ".json")).exists()
                else [primary]
            ):
                r = json.loads((folder / (p["case"] + ".json")).read_bytes())
                assert all(r[k] == p[k] for k in ("case", "A", "B", "provenance"))
                r["secondary"] = folder == extra
                records.append(r)
                n = len(r.get("ids", []))
                rows.append(
                    dict(
                        case=r["case"],
                        project=r["project"],
                        provenance=r["provenance"],
                        secondary=int(r["secondary"]),
                        strict=int(r["strict"]),
                        tests=n,
                        excluded=json.dumps([i - n for i in r.get("collected", [])]),
                        phase=r["phase"],
                        status=r["status"],
                        failures=(
                            len(r["runs"]["AB"][0]["fail"])
                            if "AB" in r.get("runs", {})
                            else ""
                        ),
                    )
                )
    assert len(rows) == 68
    write(out / "coverage.csv", rows)
    with gzip.GzipFile(str(out / "runs.json.gz"), "wb", mtime=0) as f:
        f.write(json.dumps(records, separators=(",", ":")).encode())


if __name__ == "__main__":
    package(*map(Path, sys.argv[1:]))
