"""F05 verification boundary. Failure indices always refer to the original IDs."""

import csv, gzip, json
from fractions import Fraction as F
from functools import partial
from pathlib import Path
from f04b import core, policy
from f04d import solver as d

ENGINE = "f04d.solver.interval / f04d.solver.kernel(mode=frontier)"


class VerificationError(Exception):
    pass


def require(ok, msg):
    if not ok:
        raise VerificationError(msg)


def score(a, b, D, partition):
    return F(
        sum(min(b[i] for i in g) - min(a[i] for i in g) for g in partition),
        D * len(partition),
    )


def validate(part, a, b, D, transcript, want):
    require(bool(part) and all(part), "empty block")
    require(
        sorted(i for g in part for i in g) == list(range(len(a))),
        "original ID membership",
    )
    owner = core.labels(part)
    for (i, j), answer in transcript:
        if answer != "UNKNOWN":
            require(
                (owner[i] == owner[j]) == (answer == "SAME"), "original ID relation"
            )
    require(score(a, b, D, part) == want, "original ID witness score")


def project(a, b, transcript):
    s = core.State.new(len(a))
    labels = list(range(len(a)))
    for (i, j), v in transcript:
        require(
            0 <= i < j < len(a) and v in ("SAME", "DIFFERENT", "UNKNOWN"), "bad answer"
        )
        try:
            s = s.step((i, j), v)
        except ValueError as exc:
            raise VerificationError("contradiction") from exc
        if v == "SAME":
            labels = [labels[i] if k == labels[j] else k for k in labels]
    classes = list(dict.fromkeys(labels))
    ids = {k: idx for idx, k in enumerate(classes)}
    groups = tuple(tuple(i for i, k in enumerate(labels) if k == g) for g in classes)
    edges = frozenset(
        tuple(sorted((ids[labels[i]], ids[labels[j]])))
        for (i, j), v in transcript
        if v == "DIFFERENT"
    )
    require(
        s.groups == groups and s.neg == edges and all(i < j for i, j in edges),
        "contraction",
    )
    return s, s.contract(a), s.contract(b)


def checked(a, b, D, transcript):
    s, x, y = project(a, b, transcript)
    result = d.interval(x, y, D, s.neg, solve=partial(d.kernel, mode="frontier"))
    lo, hi, left, right, tight = result
    require(tight and lo <= hi, "invalid interval")
    # Independent endpoint optimizer. Raw answers never enter a solver.
    require(core.bounds(x, y, D, s.neg)[:2] == (lo, hi), "F04-B endpoint mismatch")
    expanded = []
    for part, value in ((left, lo), (right, hi)):
        require(
            sorted(v for g in part for v in g) == list(range(len(s.groups))),
            "contracted membership",
        )
        original = tuple(tuple(i for v in group for i in s.groups[v]) for group in part)
        validate(original, a, b, D, transcript, value)
        expanded.append(original)
    return s, x, y, result, expanded


def leverage(s, x, y, result):
    return policy.select(s, x, y, result, "leverage", None)


def replay():
    from f04e.histories import recreate, contract

    name = "jinja.0"
    with gzip.open("results/F04_D/runs.json.gz") as f:
        r = next(x for x in json.load(f) if x["case"] == name and not x["secondary"])
    a, b, D, z, truth = recreate(r, 0)
    with gzip.open("results/F04_D/utility.csv.gz", "rt") as f:
        old = [
            row
            for row in csv.DictReader(f)
            if row["case"] == name
            and row["timing"] == "0"
            and row["condition"] == "clean"
        ]
    with open("results/F04_E/histories.csv") as f:
        ref = [
            row
            for row in csv.DictReader(f)
            if row["case"] == name and row["timing"] == "0"
        ]
    require(len(old) == len(ref) == 4, "frozen rows")
    ids = [r["ids"][i] for i in r["runs"]["AB"][0]["fail"]]
    rows = []
    for j, (row, other) in enumerate(zip(old, ref)):
        answers = json.loads(row["replies"])
        s, x, y, res, parts = checked(a, b, D, answers)
        u, v, neg = contract(a, b, z, answers)
        require(list(x) == u and list(y) == v and s.neg == neg, "F04-E projection")
        for t in (row, other):
            require(
                int(t["budget"]) == j
                and (F(t["lo"]), F(t["hi"])) == res[:2]
                and F(t["truth"]) == truth,
                "frozen score",
            )
        if j < 3:
            require(
                list(leverage(s, x, y, res))
                == json.loads(old[j + 1]["replies"])[-1][0],
                "leverage replay",
            )
        rows.append(
            dict(
                budget=j,
                answers=answers,
                components=s.groups,
                edges=sorted(s.neg),
                lo=str(res[0]),
                hi=str(res[1]),
                witnesses=parts,
            )
        )
    require(len(s.groups) < len(ids) and bool(s.neg), "mixed replay")
    return dict(
        engine=ENGINE, case=name, original_ids=ids, truth=str(truth), budgets=rows
    )


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
