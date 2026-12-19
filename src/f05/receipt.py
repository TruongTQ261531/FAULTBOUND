"""Close online acquisition before schedule scoring. Validate correction scope."""

from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import platform
import sys
from .repair import PROFILES


def receipt(folder):
    def load(path):
        with gzip.open(folder / path) as f:
            rows = json.load(f)
        records = {r["case"]: r for r in rows}
        assert len(records) == len(rows)
        return records

    before, after = load("initial.json.gz"), load("runs.json.gz")
    corrections = json.loads((folder / "setup.json").read_text())["corrections"]
    allowed = {
        k
        for k, r in before.items()
        if r["project"] in PROFILES
        and r["phase"] == "fixed"
        and r["status"] == "collection/process"
    }
    assert (
        set(before) == set(after)
        and {row["case"] for row in corrections} == allowed
        and len(corrections) == len(allowed)
    )
    for row in corrections:
        assert all(
            before[row["case"]][k] == row[k] for k in ("phase", "status", "attempts")
        )
    assert all(before[k] == after[k] for k in set(before) - allowed)
    times = [int((folder / s).read_text()) for s in ("start", "start-repair", "end")]
    assert times == sorted(times) and times[-1] - times[0] <= 2400

    def reasons(records):
        return Counter(r["status"] for r in records.values())

    return dict(
        python=platform.python_version(),
        workers=4,
        started_utc=datetime.fromtimestamp(times[0], timezone.utc).isoformat(),
        correction_utc=datetime.fromtimestamp(times[1], timezone.utc).isoformat(),
        completed_utc=datetime.fromtimestamp(times[2], timezone.utc).isoformat(),
        elapsed_seconds=times[2] - times[0],
        initial_sha256=hashlib.sha256(
            (folder / "initial.json.gz").read_bytes()
        ).hexdigest(),
        initial=reasons(before),
        corrections=len(allowed),
        unchanged=len(before) - len(allowed),
        final=reasons(after),
    )


if __name__ == "__main__":
    print(json.dumps(receipt(Path(sys.argv[1])), indent=2, sort_keys=True))
