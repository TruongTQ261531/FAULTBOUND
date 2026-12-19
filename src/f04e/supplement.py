"""Post-benchmark sensitivity to input normalization. Same limits and inputs."""

import csv, signal, sys, random
from pathlib import Path
from .benchmark import synthetic, clock, timer, write, check_part, d, e
from . import grid


def replay(out):
    with (out / "bench.csv").open() as f:
        expected = {
            (r["family"], r["case"], r["task"]): r["answer"]
            for r in csv.DictReader(f)
            if r["method"] == "D" and r["status"] == "exact"
        }
    result = []
    cases = list(synthetic())
    random.Random(40405).shuffle(cases)
    signal.signal(signal.SIGALRM, timer)
    for family, key, a, b, D, edges in cases:
        for task in ("threshold", "interval"):
            row = dict(family=family, case=key, method="grid", task=task)

            def call(x, y, edges, p, q):
                stat = {}
                try:
                    return grid.kernel(
                        x, y, edges, p, q, max_bits=24000, max_h=11, stats=stat
                    )
                finally:
                    row["bits"] = max(row.get("bits", 0), stat.get("bits", 0))

            try:
                begin = clock()
                signal.setitimer(signal.ITIMER_REAL, 1.5)
                if task == "threshold":
                    w = call(a, b, edges, 1, 3)
                    val = str(3 * check_part(a, b, edges, w) - len(w))
                else:
                    l, h, left, right, _ = d.interval(a, b, D, edges, call)
                    for w, v in [(left, l), (right, h)]:
                        assert check_part(a, b, edges, w) == v * D * len(w)
                    val = f"{l}|{h}"
                row.update(ns=clock() - begin, status="exact", answer=val)
                assert val == expected[family, key, task]
            except e.Limit as exc:
                row.update(status=str(exc))
            except TimeoutError:
                row.update(status="timeout")
            finally:
                signal.setitimer(signal.ITIMER_REAL, 0)
            result.append(row)
    write(out / "grid.csv", result)


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
