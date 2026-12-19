"""Compare fresh output to the archive. Exclude only clocks and memory."""

import csv, sys
from pathlib import Path
from .benchmark import summary, write

REF = Path("results/F04_E")


def data(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def compare(out):
    for f in (
        "inherited.json",
        "history.txt",
        "histories.csv",
        "histories.txt",
        "formulas.json",
    ):
        assert (REF / f).read_bytes() == (out / f).read_bytes(), f
        print(f, "byte-identical")
    for f in ("bench.csv", "grid.csv", "local.csv", "scale.csv"):

        def rows(folder):
            raw = data(folder / f)
            skip = {
                "ns",
                "peak_bytes",
                "trace_timeout",
                "local_ns",
                "full_ns",
                "full_samples",
                "local_samples",
            }
            return [{k: v for k, v in r.items() if k not in skip} for r in raw]

        first, second = rows(REF), rows(out)
        assert len(first) == len(second)
        for a, b in zip(first, second):
            if a != b:
                raise ValueError((a, b))
        print(f, len(first), "matched non-timing records")
    archived = data(REF / "bench.csv")
    for row in archived:
        for key in ("ns", "fallback", "peak_bytes"):
            if row.get(key):
                row[key] = int(row[key])
    write(out / "archived_summary.csv", list(summary(archived)))
    assert (out / "archived_summary.csv").read_bytes() == (
        REF / "summary.csv"
    ).read_bytes()
    print("archived summary regenerated")


if __name__ == "__main__":
    assert __debug__
    compare(Path(sys.argv[1]))
