"""Exploratory low-span threshold experiment, separate from the original grid."""

import sys, random, signal, resource
from pathlib import Path
from .benchmark import write, check_part, clock, timer, d, e


def run(out):
    signal.signal(signal.SIGALRM, timer)
    rows = []
    for k in range(3, 9):
        for r in range(3):
            rng = random.Random(f"40405|scale|{k}|{r}")
            s = 2 * k
            x = list(range(k)) + [s]
            edges = {(j, s) for j in range(s)} | {(j, k + j) for j in range(k)}
            edges.update(
                (i, j)
                for i in range(k)
                for j in range(i + 1, k)
                if j - i in (1, k - 1) or rng.random() < 0.35
            )
            # One initial pass in A, four passes before s in B. Ordinary
            # positions shift by -1, with random adjacent exchanges in B.
            order = list(range(s))
            rng.shuffle(order)
            a = [order.index(i) + 2 for i in range(s)] + [s + 2]
            for i in range(0, s, 2):
                if rng.randrange(2):
                    order[i], order[i + 1] = order[i + 1], order[i]
            b = [order.index(i) + 1 for i in range(s)] + [s + 5]
            assert len(d.promote(a, b, edges, 0, 1, x, "frontier")[0]) == s + 1
            ref = None
            for name in rng.sample(["D", "E"], 2):
                row = dict(k=k + 1, h=s + 1, trial=r, method=name)
                stats = {}
                try:
                    signal.setitimer(signal.ITIMER_REAL, 12)
                    st = clock()
                    if name == "D":
                        w = d.kernel(a, b, edges, cover=x)
                    else:
                        w = e.kernel(
                            a, b, edges, cover=x, local=True, max_h=17, stats=stats
                        )
                    val = check_part(a, b, edges, w)
                    row.update(
                        ns=clock() - st,
                        status="exact",
                        answer=val,
                        bits=stats.get("bits", ""),
                    )
                    if ref is None:
                        ref = val
                    assert val == ref
                except TimeoutError:
                    row.update(status="timeout")
                finally:
                    signal.setitimer(signal.ITIMER_REAL, 0)
                rows.append(row)
        write(out / "scale.csv", rows)
        print(
            "h",
            s + 1,
            "max RSS KiB",
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            flush=True,
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
