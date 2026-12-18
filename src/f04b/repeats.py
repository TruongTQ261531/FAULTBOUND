"""Development sensitivity only. Independent RNG streams by replicated case key."""

from .run import run
from .data import development, simulation, table
import concurrent.futures


def replicate(args):
    c, rep = args
    src, group, name, model, a, b, D, z, mat, n = c
    key = name + "|draw" + str(rep)
    rows, _, _, _ = run(
        (src, group, key, model, a, b, D, simulation(key, len(a), model), mat, n)
    )
    return [
        dict(
            case=name, model=model, rep=rep, policy=r[11], correct=r[14], queries=r[17]
        )
        for r in rows
        if r[10] == "clean"
        and r[11] in ("adaptive", "leverage", "uniform", "anchor")
        and r[12] == 10
    ]


if __name__ == "__main__":
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        results = pool.map(
            replicate,
            [
                (c, r)
                for c in development()
                if c[0].endswith("_all")
                for r in range(1, 5)
            ],
            chunksize=4,
        )
        table("repeats.csv", [x for sub in results for x in sub])
