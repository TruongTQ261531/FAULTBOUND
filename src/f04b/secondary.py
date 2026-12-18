"""Secondary development comparisons. Same algorithms and fresh simulated truth."""

import csv, concurrent.futures, gzip, io, json, time
from pathlib import Path
from .run import run, FIELDS
from .data import simulation, B, table
from collections import defaultdict


def cases():
    for file in sorted(Path("reference/F03R/results").glob("*.jsonl")):
        for cycle, label, m, D, a, b, z in map(
            json.loads, file.read_text().splitlines()
        ):
            if label == "duration-ml-APFDc":
                continue
            name = f"{file.stem}:{cycle}"
            # Same aligned latent assignment for every secondary metric.
            yield (
                file.stem + "_" + label,
                file.stem.split("_")[0],
                name,
                "two",
                a,
                b,
                D,
                simulation(name, m, "two"),
                int(z["material_possible"]),
                0,
            )


if __name__ == "__main__":
    assert __debug__
    start = time.monotonic()
    totals = defaultdict(lambda: [0] * 8)
    fields = "correct false abstain queries width regret exact".split()
    idx = [FIELDS.index(k) for k in fields]
    with (
        concurrent.futures.ProcessPoolExecutor(4) as pool,
        gzip.GzipFile(str(B / "secondary.csv.gz"), "wb", mtime=0) as gz,
        io.TextIOWrapper(gz, encoding="utf8", newline="") as f,
    ):
        w = csv.writer(f)
        w.writerow(FIELDS)
        for count, (rows, _, _, _) in enumerate(pool.map(run, cases(), chunksize=4), 1):
            for row in rows:
                if row[10] != "clean":
                    continue
                w.writerow(row)
                v = totals[row[0], row[11], row[12]]
                v[0] += 1
                for j, i in enumerate(idx, 1):
                    v[j] += row[i]
            if count % 500 == 0:
                print(count, round(time.monotonic() - start, 2), flush=True)
    assert count == 4330
    table(
        "secondary_curves.csv",
        [
            dict(
                panel=p,
                policy=mode,
                budget=b,
                n=v[0],
                **{k: round(x / v[0], 9) for k, x in zip(fields, v[1:])},
            )
            for (p, mode, b), v in totals.items()
        ],
    )
    print(count, time.monotonic() - start)
