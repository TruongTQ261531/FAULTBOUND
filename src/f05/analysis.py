"""Offline, exact paired APFDc analysis of the locked F05 panel."""

import csv, gzip, json, sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from f04b import core
from .adapter import (
    ENGINE,
    VerificationError,
    require,
    score,
    checked,
    leverage,
    replay,
)
from .screen import reason
from .readback import verify

PANELS = ("historical", "reconstructed")
OUTCOMES = ("strict", "tie", "unresolved", "incorrect")


def sign(x):
    return int(x > 0) - int(x < 0)


def additional(coverage):
    masks = [sum(1 << line for line in lines) for lines in coverage]
    # Ordinals follow original lexical node IDs. Integer masks are exact sets.
    available = list(range(len(masks)))
    seen = 0
    result = []
    while available:
        i = max(available, key=lambda i: (masks[i] & ~seen).bit_count())
        if not masks[i] & ~seen:
            seen = 0
            i = max(available, key=lambda i: masks[i].bit_count())
        seen |= masks[i]
        result.append(i)
        available.remove(i)
    return result


def verify_input(r):
    n = len(r["ids"])
    expected = list(range(n))
    require(n == len(set(r["ids"])) and n > 0, "id collision")
    for mode in ("fixed", "A", "B", "AB"):
        u, v = r["runs"][mode]
        for run in (u, v):
            require(
                sorted(run["order"]) == expected and len(run["ns"]) == n,
                "bad invocation order",
            )
            require(all(type(t) is int and t >= 0 for t in run["ns"]), "invalid timing")
            require(
                run["fail"] == sorted(set(run["fail"]))
                and set(run["fail"]) <= set(expected),
                "invalid failure IDs",
            )
        require(u["fail"] == v["fail"], "unstable verdict")
    require(not r["runs"]["fixed"][0]["fail"] and not reason(r), "ineligible mapping")
    require(
        len(r["coverage"]) == n and sorted(r["trace_order"]) == expected,
        "trace alignment",
    )
    require(2 * sum(map(bool, r["coverage"])) >= n and r["lines"], "empty trace")
    require(all(s == sorted(set(s)) for s in r["coverage"]), "noncanonical line IDs")
    require(
        {i for s in r["coverage"] for i in s} == set(range(len(r["lines"]))),
        "line universe",
    )


def direct(order, cost, bytest):
    """Integrate the fraction of detected faults over execution, separately by schedule."""
    found = set()
    area = 0
    for i in order:
        before = len(found)
        if i in bytest:
            found.add(bytest[i])
        area += cost[i] * (before + len(found))
    require(found == set(bytest.values()), "incomplete detection")
    return F(area, 2 * sum(cost.values()) * len(found))


def decision(lo, hi, truth):
    win = core.winner(lo, hi)
    if win:
        return "strict" if win == sign(truth) else "incorrect"
    if lo == hi == 0:
        return "tie" if not truth else "incorrect"
    return "unresolved"


def evaluate(r, A, timing):
    runs = r["runs"]

    def costs(mode):
        x, y = runs[mode]
        return {
            i: (u + v, u, v)[timing] for i, (u, v) in enumerate(zip(x["ns"], y["ns"]))
        }

    baseline, cost = costs("fixed"), costs("AB")
    B = sorted(baseline, key=baseline.__getitem__)
    failed = runs["AB"][0]["fail"]
    group = set(runs["A"][0]["fail"])
    z = [int(i not in group) for i in failed]
    a, D = core.midpoint(A, cost, failed)
    b, d = core.midpoint(B, cost, failed)
    require(D == d, "normalization")
    bytest = dict(zip(failed, z))
    va = direct(A, cost, bytest)
    vb = direct(B, cost, bytest)
    truth = va - vb
    ref = [[i for i, v in enumerate(z) if v == j] for j in (0, 1)]
    require(score(a, b, D, ref) == truth, "reference APFDc")
    one = sign(min(b) - min(a))
    many = sign(sum(b) - sum(a))
    guess = one if one == many else 0
    m = len(z)
    trace = dict(
        case=r["case"],
        timing=timing,
        engine=ENGINE,
        failure_ids=[r["ids"][v] for v in failed],
        failures_in_suite=failed,
        coverage_order=A,
        qtf_order=B,
        coordinates=[a, b],
        D=D,
        labels=z,
        steps=[],
    )
    log = []
    out = []
    prior = None
    for budget in range(4):
        s, x, y, result, parts = checked(a, b, D, log)
        lo, hi = result[:2]
        status = decision(lo, hi, truth)
        require(lo <= truth <= hi, "reference outside bounds")
        require(status != "incorrect", "false certificate")
        if prior:
            require(prior[0] <= lo <= hi <= prior[1], "bounds widened")
        else:
            require(
                lo <= F(min(b) - min(a), D) <= hi
                and lo <= F(sum(b) - sum(a), D * m) <= hi,
                "extreme values",
            )
        prior = (lo, hi)
        row = dict(
            project=r["project"],
            case=r["case"],
            panel=r["provenance"],
            timing=timing,
            budget=budget,
            n=len(cost),
            m=m,
            A_score=str(va),
            B_score=str(vb),
            truth=str(truth),
            one=one,
            singletons=many,
            guess=guess,
            lo=str(lo),
            hi=str(hi),
            width=str(hi - lo),
            outcome=status,
            win=core.winner(lo, hi),
            requests=len(log),
        )
        out.append(row)
        trace["steps"].append(
            dict(
                budget=budget,
                answers=list(log),
                groups=s.groups,
                edges=sorted(s.neg),
                lo=str(lo),
                hi=str(hi),
                witnesses=parts,
            )
        )
        if budget == 3 or status != "unresolved":
            continue
        pair = leverage(s, x, y, result)
        require(
            pair is not None and pair not in [p for p, _ in log],
            "invalid leverage query",
        )
        i, j = pair
        log.append((pair, "SAME" if z[i] == z[j] else "DIFFERENT"))
    return out, trace


def counted(rows):
    counts = Counter(row["outcome"] for row in rows)
    require(set(counts) <= set(OUTCOMES), "status")
    return {k: counts[k] for k in OUTCOMES}


def agreement(rows):
    asserted = [r for r in rows if r["guess"]]
    blocked = [r for r in asserted if r["outcome"] == "unresolved"]
    wrong = [r for r in blocked if sign(F(r["truth"])) != r["guess"]]
    return dict(
        agree=len(asserted),
        withheld=len(blocked),
        wrong_guess=len(wrong),
        correct_guess=len(blocked) - len(wrong),
        wrong_against_tie=sum(F(r["truth"]) == 0 for r in wrong),
    )


def gate(primary, complete=True, errors=()):
    n = len(primary)
    projects = len({r["project"] for r in primary})
    intermediate = [r for r in primary if r["m"] >= 3]
    enough = (
        n >= 10
        and projects >= 3
        and len(intermediate) >= 3
        and len({r["project"] for r in intermediate}) >= 2
    )
    if errors or any(r["outcome"] == "incorrect" for r in primary):
        return "FAIL_VERIFICATION"
    if not complete or not enough:
        return "BLOCKED_INPUT"
    return "PASS"


def write(path, rows):
    if not rows:
        path.write_text("")
        return
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def aggregate(rows, projects):
    zero, budgets = [], []
    for timing in range(3):
        for panel in PANELS:
            for project in [*projects, "ALL"]:
                group = [
                    r
                    for r in rows
                    if r["panel"] == panel
                    and r["timing"] == timing
                    and (project == "ALL" or r["project"] == project)
                ]
                for b in range(4):
                    block = [r for r in group if r["budget"] == b]
                    k = dict(
                        panel=panel, project=project, timing=timing, cases=len(block)
                    )
                    if b == 0:
                        zero.append(dict(k, **agreement(block)))
                    budgets.append(
                        dict(
                            k,
                            budget=b,
                            **counted(block),
                            requests=sum(r["requests"] for r in block)
                        )
                    )
    return zero, budgets


def run(root, out):
    out.mkdir(exist_ok=True, parents=True)
    projects = json.loads((root / "projects.json").read_text())
    pairs = (
        json.loads((root / "pairs.json").read_text())
        if (root / "pairs.json").exists()
        else {}
    )
    require(
        projects == json.loads(Path("results/F05/projects.json").read_text()),
        "locked roster",
    )
    require(set(pairs) <= set(projects), "project roster")
    locked = json.loads(Path("results/F05/pairs.json").read_text())
    matched = pairs == locked
    pairs = {k: pairs.get(k, dict(error="missing input", pairs=[])) for k in projects}
    require(
        json.loads(json.dumps(replay()))
        == json.loads((root / "adapter.json").read_text()),
        "adapter replay mismatch",
    )
    records = []
    if (root / "runs.json.gz").is_file():
        with gzip.open(root / "runs.json.gz") as f:
            records = json.load(f)
    # Previous projects can never increase new-project accrual.
    names = {name.split("/")[1] for name in projects}
    records = [r for r in records if r["project"] in names]
    byid = {r["case"]: r for r in records}
    require(len(records) == len(byid), "duplicate case IDs")
    summary = []
    ledger = []
    traces = []
    rows = []
    errors = []
    for remote, v in pairs.items():
        project = remote.split("/")[-1]
        for panel in PANELS:
            ps = [p for p in v["pairs"] if p["provenance"] == panel]
            counts = Counter()
            patches = []
            for p in ps:
                r = byid.pop(p["case"], None)
                state = r["status"] if r else "missing"
                counts[state] += 1
                ledger.append(
                    dict(
                        project=project,
                        case=p["case"],
                        panel=panel,
                        A=p["A"],
                        B=p["B"],
                        phase=r["phase"] if r else "",
                        status=state,
                        retained=len(r.get("ids", [])) if r else "",
                        attempts=len(r["attempts"]) if r else 0,
                    )
                )
                if state != "eligible":
                    continue
                patches.extend([p["A"], p["B"]])
                try:
                    require(
                        r["project"] == project
                        and all(r[k] == p[k] for k in ("A", "B", "case", "provenance")),
                        "patch identity",
                    )
                    require(
                        (panel == "historical")
                        == (p["prior_digest"] == p["digests"]["AB"])
                        and p["digests"]["AB"] == p["digests"]["BA"],
                        "patch provenance",
                    )
                    verify_input(r)
                    order = additional(r["coverage"])
                    for t in range(3):
                        outcomes, trace = evaluate(r, order, t)
                        rows.extend(outcomes)
                        traces.append(trace)
                except (
                    VerificationError,
                    AssertionError,
                    ValueError,
                    ArithmeticError,
                    IndexError,
                    KeyError,
                    TypeError,
                ) as exc:
                    errors.append([r["case"], type(exc).__name__, str(exc)])
            summary.append(
                dict(
                    project=project,
                    panel=panel,
                    acquisition=v.get("error", "ok"),
                    screened=len(ps),
                    eligible=counts["eligible"],
                    distinct_patches=len(set(patches)),
                    reused_slots=len(patches) - len(set(patches)),
                    exclusions=json.dumps(
                        {k: n for k, n in sorted(counts.items()) if k != "eligible"}
                    ),
                )
            )
    require(not byid, "unmatched inputs")
    complete = (
        matched
        and not any(r["status"] in ("missing", "total time limit") for r in ledger)
        and not any(v.get("error") for v in pairs.values())
    )
    primary = [
        r
        for r in rows
        if r["panel"] == "historical" and r["timing"] == r["budget"] == 0
    ]
    zero, budgets = aggregate(rows, [remote.split("/")[-1] for remote in projects])
    for file, table in [
        ("attrition", summary),
        ("screen", ledger),
        ("cases", rows),
        ("agreement", zero),
        ("budgets", budgets),
    ]:
        write(out / (file + ".csv"), table)
    (out / "witnesses.jsonl").write_text(
        "".join(json.dumps(t, separators=(",", ":")) + "\n" for t in traces)
    )
    if complete and not errors:
        try:
            verify(root, out)
        except (ValueError, KeyError, TypeError, IndexError, ArithmeticError) as exc:
            errors.append(["readback", type(exc).__name__, str(exc)])
    status = gate(primary, complete, errors)
    state = dict(
        GateB=status,
        GateC="HOLD",
        engine=ENGINE,
        complete=complete,
        errors=errors,
        screened=len(ledger),
        historical=len(primary),
        historical_projects=len({r["project"] for r in primary}),
        intermediate=sum(r["m"] >= 3 for r in primary),
        intermediate_projects=len({r["project"] for r in primary if r["m"] >= 3}),
        verified_rows=len(rows),
        witnesses=2 * len(rows),
    )
    (out / "gate.json").write_text(json.dumps(state, indent=2) + "\n")
    print(state)
    return status


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    try:
        status = run(root, out)
    except (
        VerificationError,
        AssertionError,
        ValueError,
        ArithmeticError,
        IndexError,
        KeyError,
        TypeError,
    ) as e:
        (out / "gate.json").write_text(
            json.dumps(dict(GateB="FAIL_VERIFICATION", error=str(e))) + "\n"
        )
        raise
    if status == "FAIL_VERIFICATION":
        sys.exit(1)
