"""Index the first usable pytest diagnostic in each retained worker error tail."""

import ast
import csv
from pathlib import Path
import re
import sys


def summarize(folder):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("pass", "case", "phase", "diagnostic"))
    for stage in ("screen", "repair"):
        rows = []
        for line in (folder / (stage + ".log")).read_text().splitlines():
            m = re.fullmatch(r"(\S+) (\S+\.\d+) (fixed|A|B|AB) (b['\"].*)", line)
            if not m:
                continue
            tail = ast.literal_eval(m[4]).decode(errors="replace")
            message = next(
                (s[4:] for s in tail.splitlines() if s.startswith("E   ")),
                "no pytest error in retained tail",
            )
            message = message.split(" (/")[0].split(" (from:")[0]
            rows.append((stage, m[2], m[3], message))
        writer.writerows(sorted(rows))


if __name__ == "__main__":
    summarize(Path(sys.argv[1]))
