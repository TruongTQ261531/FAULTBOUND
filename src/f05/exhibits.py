"""Render the manuscript's principal tables directly from verified results."""

import csv
import json
import sys
from pathlib import Path


def tables(directory):
    def read(name):
        with (directory / f"{name}.csv").open() as stream:
            return list(csv.DictReader(stream))

    def render(headers, data):
        parts = [headers, ["---", *(["---:"] * (len(headers) - 1))], *data]
        return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in parts)

    by_project = read("attrition")
    zero = read("agreement")
    budgets = read("budgets")
    for panel in ("historical", "reconstructed"):
        observed = [r for r in zero if r["panel"] == panel and r["timing"] == "0"]
        screen = {
            r["project"]: int(r["screened"]) for r in by_project if r["panel"] == panel
        }
        screen["ALL"] = sum(screen.values())
        yield render(
            ["Project", "Tried", "Kept", "Agree", "Held", "Wrong", "Right"],
            [
                [
                    r["project"],
                    screen[r["project"]],
                    r["cases"],
                    r["agree"],
                    r["withheld"],
                    r["wrong_guess"],
                    r["correct_guess"],
                ]
                for r in observed
            ],
        )
        yield render(
            ["Budget", "Win", "Tie", "Open", "False", "Requests"],
            [
                [
                    r[k]
                    for k in (
                        "budget",
                        "strict",
                        "tie",
                        "unresolved",
                        "incorrect",
                        "requests",
                    )
                ]
                for r in budgets
                if r["timing"] == "0" and r["panel"] == panel and r["project"] == "ALL"
            ],
        )
    yield render(
        ["Timing", "Agree", "Held", "Wrong", "Right", "Wins at 0/1/2/3"],
        [
            [
                t,
                r["agree"],
                r["withheld"],
                r["wrong_guess"],
                r["correct_guess"],
                " / ".join(
                    z["strict"]
                    for z in budgets
                    if z["timing"] == str(i)
                    and z["panel"] == "historical"
                    and z["project"] == "ALL"
                ),
            ]
            for i, t in enumerate(("Median", "Run 1", "Run 2"))
            for r in zero
            if r["timing"] == str(i)
            and r["panel"] == "historical"
            and r["project"] == "ALL"
        ],
    )
    for panel in ("historical", "reconstructed"):
        subset = [r for r in by_project if r["panel"] == panel]
        reasons = sorted(
            {reason for r in subset for reason in json.loads(r["exclusions"])}
        )
        yield render(
            ["Reason", "Cases"],
            [
                [key, sum(json.loads(r["exclusions"]).get(key, 0) for r in subset)]
                for key in reasons
            ],
        )


if __name__ == "__main__":
    draft = Path("docs/research/F05_MANUSCRIPT.md").read_text()
    for index, table in enumerate(tables(Path(sys.argv[1])), 1):
        if table not in draft:
            raise ValueError(
                f"Draft table {index} differs from the recomputed observations"
            )
    print("Verified the seven reporting tables in the manuscript.")
