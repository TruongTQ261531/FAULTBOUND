"""Secondary exact preprocessing comparison. No acquisition or threshold search."""

import sys, random
from time import perf_counter_ns
from pathlib import Path
from .benchmark import synthetic, write, e


def trial(a, b, edges, local):
    x = e.greedy_cover(edges)
    c, t, _, g = e.d.promote(a, b, edges, 1, 3, x, "frontier")
    reps = e.d.retain(a, b, c, t, g, 3, "frontier")
    rows = list(e.slots(a, b, 1, 3, edges, c, reps, g, True, local))
    return e.losses(rows, len(c), False, True, local), rows


def main(out):
    rng = random.Random(40405)
    measurements = []
    for family, key, a, b, D, edges in synthetic():
        vals = []
        times = [[], []]
        for _ in range(5):
            for mode in rng.sample([0, 1], 2):
                before = perf_counter_ns()
                row = trial(a, b, edges, mode)
                times[mode].append(perf_counter_ns() - before)
                vals.append(row)
        assert all(row == vals[0] for row in vals)
        measurements.append(
            dict(
                family=family,
                case=key,
                full_ns=sorted(times[0])[2],
                local_ns=sorted(times[1])[2],
                full_samples=times[0],
                local_samples=times[1],
            )
        )
    write(out / "local.csv", measurements)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
