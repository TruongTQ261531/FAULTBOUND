"""Independent integer formulation with an a-minimum leader per block."""

from ortools.sat.python import cp_model
from f04b.core import value
from .solver import check


def kernel(a, b, edges, p=0, q=1, seconds=2):
    check(a, b, edges, p, q)
    if min(b) < 0:
        raise ValueError("nonnegative detection times expected")
    m = cp_model.CpModel()
    ids = sorted(range(len(a)), key=a.__getitem__)
    rows = [{} for _ in a]
    score = []
    for h, j in enumerate(ids):
        col = {i: m.new_bool_var(f"x{i}_{j}") for i in ids[h:]}
        active = col[j]
        earliest = m.new_int_var(0, b[j], f"b{j}")
        m.add(earliest <= b[j] * active)
        for i, x in col.items():
            rows[i][j] = x
            if i != j:
                m.add(x <= active)
                m.add(earliest <= b[i]).only_enforce_if(x)
        for x, y in edges:
            if x in col and y in col:
                m.add(col[x] + col[y] <= 1)
        score.append(q * earliest - (q * a[j] + p) * active)
    for row in rows:
        m.add_exactly_one(row.values())
    m.maximize(sum(score))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = seconds
    status = solver.solve(m)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(m.validate())
    if status != cp_model.OPTIMAL:
        raise TimeoutError(solver.status_name(status))
    part = tuple(
        tuple(i for i, row in enumerate(rows) if j in row and solver.value(row[j]))
        for j in ids
        if solver.value(rows[j][j])
    )
    if q * value(a, b, part) - p * len(part) != solver.value(sum(score)):
        raise ArithmeticError
    return part
