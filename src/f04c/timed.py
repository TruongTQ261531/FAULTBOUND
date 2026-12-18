"""Clean conditional diagnostic replays on exact timed joins."""

from pathlib import Path
import random
import json
import sys
import statistics
from f04b.core import State, winner
from f04b.sign_audit import possible
from f04b.policy import select
from f04b.tree import score
from .solver import bounds
from .policies import Decision, POLICIES
from .evaluate import table


def run(path):
    records = []
    for row in json.loads((path / "join.json").read_bytes()):
        if row["status"] != "eligible":
            continue
        name = row["path"]
        a, b, D, z = [row[k] for k in ("a", "b", "D", "z")]
        truth = score(a, b, z) / D
        direction = (truth > 0) - (truth < 0)
        m = len(z)
        ref = Decision(a, b, D) if m <= 6 else None
        for method in POLICIES if ref else POLICIES[:4]:
            for trial in range(20 if method == "uniform" else 1):
                rng = random.Random(f"40403|{name}|{trial}")
                s = State.new(m)
                log = []
                if ref:
                    mask = ref.world.all
                for step in range(4):
                    x, y = s.contract(a), s.contract(b)
                    res = bounds(x, y, D, s.neg, "sweep")
                    w = winner(*res[:2])
                    if ref:
                        assert ref.hull(mask) == res[:2]
                    if step == 0:
                        initial = w
                    if w or step == 3 or res[0] == res[1] == 0:
                        break
                    if method in POLICIES[:4]:
                        pair = select(s, x, y, res, method, rng)
                    else:
                        pair = ref.solve(mask, 3 - step if method == "optimal" else 1)[
                            1
                        ]
                    if not pair:
                        break
                    same = z[pair[0]] == z[pair[1]]
                    log.append((pair, same))
                    s = s.step(pair, "SAME" if same else "DIFFERENT")
                    if ref:
                        event = ref.world.masks[pair]
                        mask &= event if same else ~event
                assert possible(x, y, s.neg) == (res[1] >= 0)
                assert possible(y, x, s.neg) == (res[0] <= 0)
                assert res[0] <= truth <= res[1] and (not w or w == direction)
                records.append(
                    dict(
                        case=name,
                        m=m,
                        trial=trial,
                        method=method,
                        initial=int(bool(initial)),
                        correct=int(bool(w)),
                        false=int(bool(w and w != direction)),
                        abstain=int(not w),
                        queries=len(log),
                        truth=str(truth),
                        lo=str(res[0]),
                        hi=str(res[1]),
                        log=json.dumps(log),
                        regret=float(max(0, -truth if sum(res[:2]) >= 0 else truth)),
                    )
                )
    if not records:
        raise ValueError("No eligible versions")
    table(path / "timed.csv", records)
    summary = []
    for small in (False, True):
        for method in POLICIES if small else POLICIES[:4]:
            r = [
                x
                for x in records
                if x["method"] == method and (not small or x["m"] <= 6)
            ]
            if r:
                summary.append(
                    dict(
                        small=small,
                        method=method,
                        cases=len({x["case"] for x in r}),
                        trials=len(r),
                        **{
                            k: statistics.mean(x[k] for x in r)
                            for k in [
                                "initial",
                                "correct",
                                "false",
                                "abstain",
                                "queries",
                                "regret",
                            ]
                        },
                    )
                )
    table(path / "timed_summary.csv", summary)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
