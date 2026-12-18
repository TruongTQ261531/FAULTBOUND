"""Isolate matching cost after sorting. Excludes gain and coordinate preparation."""

from random import Random
from time import perf_counter_ns
import tracemalloc
from pathlib import Path
import sys
from .matching import sweep, ordered, hungarian
from .bench import write, summarize


def run(out):
    out.mkdir(exist_ok=True, parents=True)
    rows = []
    rng = Random(4040305)
    for n, r in [(16, 8), (1000, 7), (1000, 64), (10000, 32), (100000, 7)]:
        for k in range(11):
            x = sorted(rng.randrange(1000000) for _ in range(r))
            y = sorted(rng.randrange(1000000) for _ in range(n))
            d = [max(v - 500000, rng.randrange(1000000)) for v in y]
            methods = ["sweep", "monge"]
            if n * r * r <= 5000000:
                methods.append("hungarian")
            rng.shuffle(methods)
            expected = None
            for alg in methods:

                def call():
                    if alg == "sweep":
                        return sweep(x, y, d, 1)
                    mat = [[off + max(0, h - v) for off, v in zip(d, y)] for h in x]
                    return (ordered if alg == "monge" else hungarian)(mat)

                start = perf_counter_ns()
                indices = call()
                ns = perf_counter_ns() - start
                total = sum(
                    d[j] + max(0, h - y[j]) for h, j in zip(x, indices, strict=True)
                )
                assert len(set(indices)) == r and min(indices) >= 0
                if expected is None:
                    expected = total
                assert total == expected
                row = dict(
                    cell=f"{n}-{r}",
                    task="matching",
                    case=k,
                    algorithm=alg,
                    output=total,
                    ns=ns,
                    status="exact",
                )
                if k == 0:
                    tracemalloc.start()
                    call()
                    row["bytes"] = tracemalloc.get_traced_memory()[1]
                    tracemalloc.stop()
                rows.append(row)
    write(out / "bench.csv", rows)
    summarize(out, rows)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
