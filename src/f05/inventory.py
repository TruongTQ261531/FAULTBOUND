"""Read frozen evidence in place. Never combine cohorts or run a benchmark."""

import csv, gzip, json
from collections import Counter
from pathlib import Path

root = Path("results")
C, D, E = [root / ("F04_" + s) for s in "CDE"]


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def inventory():
    injections = {
        r["project"]: len(r["pairs"])
        for r in json.loads((C / "panel.json").read_text())
    }
    joins = json.loads((C / "join.json").read_text())
    closure = json.loads((D / "closure.json").read_text())
    with gzip.open(D / "runs.json.gz") as f:
        runs = json.load(f)
    history = read(E / "histories.csv")
    held = [r for r in history if r["panel"] == "historical"]
    base = [r for r in held if r["budget"] == r["timing"] == "0"]
    cell = read(E / "summary.csv")
    groups = {(r["family"], r["task"]) for r in cell}

    def total(m, k):
        return sum(int(r[k]) for r in cell if r["method"] == m)

    return dict(
        controlled_by_project=injections,
        transplants=dict(
            screened=len(joins),
            eligible=sum(r["status"] == "eligible" for r in joins),
            timed_rows=len(read(C / "timed.csv")),
        ),
        closure=dict(
            screened=len(closure),
            versions=sorted(r["version"] for r in closure if r["status"] == "eligible"),
        ),
        python_screened=len(runs),
        python_eligible=Counter(
            (
                "secondary"
                if r["secondary"]
                else (
                    "dev_" if r["project"] in ("pyflakes", "pycodestyle") else "held_"
                )
                + r["provenance"]
            )
            for r in runs
            if r["status"] == "eligible"
        ),
        histories_rows=len(history),
        old_historical=dict(
            n=len(base),
            agrees=sum(int(r["agree"]) for r in base),
            withheld=[
                r["case"] for r in base if r["agree"] == "1" and r["strict"] == "0"
            ],
            wrong=[r["case"] for r in base if r["wrong"] == "1"],
            timing_errors=[
                sum(
                    int(r["wrong"])
                    for r in held
                    if r["budget"] == "0" and int(r["timing"]) == t
                )
                for t in range(3)
            ],
            two_issues=sum(int(r["issues"]) for r in base),
            wrong_two_issues=[
                r["case"] for r in base if r["issues"] == r["wrong"] == "1"
            ],
            leverage=[
                sum(
                    int(r["strict"] != "0")
                    for r in held
                    if r["timing"] == "0" and int(r["budget"]) == b
                )
                for b in range(4)
            ],
            hindsight_at_three=sum(r["hindsight"] != ">3" for r in base),
        ),
        grid={
            m: dict(
                calls=total(m, "total"),
                exact=total(m, "exact"),
                digits=total(m, "digits"),
            )
            for m in ("D", "E")
        },
        grid_cells=len(groups),
        fastest_complete_D=sum(
            min(
                (float(r["median_ms"]), r["method"])
                for r in cell
                if (r["family"], r["task"]) == group and r["total"] == r["exact"]
            )[1]
            == "D"
            for group in groups
        ),
    )


if __name__ == "__main__":
    print(json.dumps(inventory(), indent=2, sort_keys=True))
