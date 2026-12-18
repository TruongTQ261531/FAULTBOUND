"""Separate exploratory transplant panel, no inference about a complete suite."""

import concurrent.futures, csv, gzip, io, json, sys
from pathlib import Path
from .data import B, synthetic, digest
from .run import run, FIELDS
import numpy as np
import pandas as pd


def load(folder):
    audit = {}
    for project in ["Chart", "Closure", "Lang", "Math", "Time"]:
        seen = set()
        text = (folder / (project + ".json")).read_bytes()
        raw = json.loads(text)
        exclusions = {}
        for version, groups in sorted(raw.items(), key=lambda item: int(item[0])):
            names = [name for names in groups.values() for name in names]
            identity = tuple(sorted(tuple(sorted(group)) for group in groups.values()))
            if (
                len(groups) < 2
                or not all(groups.values())
                or not all(isinstance(n, str) and n.strip() for n in names)
            ):
                exclusions[version] = "invalid"
            elif len(names) != len(set(names)):
                exclusions[version] = "duplicate_or_overlap"
            elif identity in seen:
                exclusions[version] = "duplicate_partition"
            else:
                seen.add(identity)
                yield synthetic(
                    "transplant",
                    project,
                    project + "-" + version,
                    {n: g for g, ns in groups.items() for n in ns},
                )
        audit[project] = dict(
            total=len(raw),
            kept=len(seen),
            excluded=exclusions,
            sha256=digest(text.decode()),
        )
    (B / "transplant.json").write_text(json.dumps(audit, indent=2) + "\n")


if __name__ == "__main__":
    assert __debug__
    folder = Path(sys.argv[1]) / "Defects4J-multifault/multiple_faults"
    with (
        concurrent.futures.ProcessPoolExecutor(4) as pool,
        gzip.GzipFile(str(B / "transplant.csv.gz"), "wb", mtime=0) as f,
        io.TextIOWrapper(f, encoding="utf8", newline="") as stream,
    ):
        w = csv.writer(stream)
        w.writerow(FIELDS)
        for rows, *_ in pool.map(run, load(folder), chunksize=3):
            w.writerows(rows)
    df = pd.read_csv(B / "transplant.csv.gz")
    assert not df["false"].sum()
    curves = df.groupby(["policy", "budget"])[
        [
            "correct",
            "false",
            "abstain",
            "same",
            "different",
            "queries",
            "width",
            "regret",
            "exact",
        ]
    ].mean()
    curves["cases"] = df.groupby(["policy", "budget"]).size()
    curves.to_csv(B / "transplant_curves.csv")
    mat = df[df.budget == 10].pivot(
        index=["cluster", "case"], columns="policy", values="correct"
    )
    print(mat.groupby(level=0).adaptive.agg(["size", "sum", "mean"]))
    for pol in ("leverage", "uniform"):
        d = mat.adaptive - mat[pol]
        agg = d.groupby(level=0).agg(["size", "sum"])
        s = np.random.default_rng(40427).integers(len(agg), size=(4000, len(agg)))
        boot = agg["sum"].values[s].sum(axis=1) / agg["size"].values[s].sum(axis=1)
        print(pol, mat[pol].sum(), d.mean(), np.quantile(boot, [0.025, 0.975]))
