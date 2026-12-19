"""Regenerate the study figure from published data. No plotting dependencies."""

import csv, sys
from math import log2
from pathlib import Path
from statistics import median


def draw(out):
    root = Path("results/F04_E")
    with (root / "histories.csv").open() as f:
        hist = [
            r
            for r in csv.DictReader(f)
            if r["timing"] == "0" and r["panel"] == "historical"
        ]
    with (root / "scale.csv").open() as f:
        times = {
            (int(r["h"]), int(r["trial"]), r["method"]): int(r["ns"])
            for r in csv.DictReader(f)
            if r["status"] == "exact"
        }
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="425" viewBox="0 0 1060 425">',
        "<title>Retrospective evidence and a separate synthetic timing experiment</title>",
        '<rect width="1060" height="425" fill="white"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#17324b">',
    ]

    def text(x, y, t, size=14, b=False, align="start"):
        weight = 700 if b else 400
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{align}">{t}</text>'
        )

    def rect(x, y, w, h, color):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    text(32, 42, "Historical pairs  /  APFDc", 21, True)
    text(32, 70, "22 cases with retrospective intervention labels", 15)
    colors = ["#00756f", "#c34828", "#dfe6ec"]
    for x, c, name in zip([32, 164, 283], colors, ["Correct", "Wrong", "Withheld"]):
        rect(x, 99, 14, 14, c)
        text(x + 21, 111, name)
    for idx, (label, budget) in enumerate(
        [
            ("Extremes", 0),
            ("0 queries", 0),
            ("1 query", 1),
            ("2 queries", 2),
            ("3 queries", 3),
        ]
    ):
        part = [r for r in hist if int(r["budget"]) == budget]
        wrong = sum(int(r["wrong"]) for r in part) if idx == 0 else 0
        total = sum(int(r["agree"] if idx == 0 else r["strict"]) != 0 for r in part)
        y = 137 + idx * 43
        text(32, y + 20, label)
        x = 133
        for value, c in zip([total - wrong, wrong, len(part) - total], colors):
            if value:
                rect(x, y, value * 16, 30, c)
                svg.append(
                    '<g fill="' + ("#17324b" if c == colors[2] else "white") + '">'
                )
                text(x + value * 8, y + 20, value, 14, True, "middle")
                svg.append("</g>")
                x += value * 16
    text(32, 392, "All four misleading agreements remain undecided.", 14, True)
    rect(520, 25, 1, 376, "#ccd6e0")
    text(557, 42, "Synthetic schedules  /  APFD", 21, True)
    text(557, 70, "D time divided by E time at the zero threshold", 15)
    text(557, 101, "Three paired trials per core size. Line shows medians.", 14)

    def ypos(r):
        return round(275 - 50 * log2(r), 2)

    for v in (0.5, 1, 2, 4, 8):
        y = ypos(v)
        rect(605, y, 414, 1.5, "#47647b" if v == 1 else "#dfe6ec")
        text(593, y + 5, str(v) + "×", 13, v == 1, "end")
    line = []
    for j, h in enumerate(range(7, 18, 2)):
        x = 632 + 72 * j
        ratios = [times[h, t, "D"] / times[h, t, "E"] for t in range(3)]
        text(x, 356, h, 14, True, "middle")
        for dx, r in zip([-8, 0, 8], ratios):
            svg.append(f'<circle cx="{x + dx}" cy="{ypos(r)}" r="4" fill="#75adb0"/>')
        line.append(f"{x},{ypos(median(ratios))}")
    svg.append(
        '<polyline points="'
        + " ".join(line)
        + '" stroke="#00756f" fill="none" stroke-width="3"/>'
    )
    text(805, 392, "Core size h     ·     Above 1× favors E", 14, True, "middle")
    svg.append("</g></svg>")
    (out / "evidence.svg").write_text("\n".join(svg) + "\n")


if __name__ == "__main__":
    draw(Path(sys.argv[1]))
