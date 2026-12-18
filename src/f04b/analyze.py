"""Descriptive case-weighted estimates and paired cluster resampling."""

from .data import B, table
import pandas as pd
import numpy as np
from .policy import BASE, SMALL

df = pd.read_csv(B / "runs.csv.gz", keep_default_na=False)
df["safe002"] = pd.to_numeric(df.safe002, errors="coerce")
df["issued_cost"] = df.queries.where(df.correct == 1)
df["all"] = df.source.str.endswith("_all")
df["first"] = df.source.str.endswith("_first")
df["mfci"] = df.source.isin(["defects4j", "bears", "bugswarm"])
df["density"] = df.m / df.n.where(df.n > 0)
df["missing_rate"] = df.unknown
df["forced_correct"] = ((df.lo + df.hi >= 0) == (df.sign == 1)) & (df.sign != 0)
assert (df.correct + df["false"] + df.abstain == 1).all()
assert not df.query("regime != 'noise'")["false"].sum()
assert (df["queries"] == df.same + df.different + df.unknown).all()
assert (df.queries <= df.budget).all()
assert df[df.budget.eq(10)].shape[0] * 11 == len(df)
panels = {
    "ABB": df["all"],
    "material": df["all"] & df.material.eq(1),
    "first": df["first"],
    "MFCI": df.mfci,
    "smallABB": df["all"] & df.m.le(5),
    "smallMFCI": df.mfci & df.m.le(5),
    "smallInject": df.source.eq("inject") & df.m.le(5),
}
panels.update({k: df.source.eq(k) for k in sorted(df.source.unique())})
metrics = [
    "correct",
    "false",
    "abstain",
    "issued_cost",
    "queries",
    "same",
    "different",
    "unknown",
    "width",
    "regret",
    "exact",
    "safe002",
    "forced_correct",
]
curves = []
contrasts = []
for name, mask in panels.items():
    sub = df[mask]
    if sub.empty:
        continue
    keys = ["regime", "policy", "budget"]
    agg = sub.groupby(keys)
    frame = agg[metrics].mean()
    frame["cases"] = agg.size()
    frame["panel"] = name
    curves.append(frame.reset_index())
    if name not in [
        "ABB",
        "MFCI",
        "material",
        "inject",
        "first",
        "paintcontrol_all",
        "iofrol_all",
        "smallABB",
        "smallMFCI",
        "smallInject",
        "defects4j",
        "bears",
        "bugswarm",
    ]:
        continue
    t = sub[(sub.regime == "clean") & (sub.budget == 10)]
    wide = t.pivot(
        index=["cluster", "case", "model"], columns="policy", values="correct"
    )
    competitors = [
        p for p in list(BASE[:-1]) + list(SMALL) if p in wide and wide[p].notna().all()
    ]
    best = max(competitors, key=lambda p: wide[p].mean())
    for p in competitors:
        d = wide.adaptive - wide[p]
        # Cycle clusters for ABB, project within dataset for MFCI, module for injection.
        c = d.groupby(
            level="case" if t["all"].all() or t["first"].all() else "cluster"
        ).agg(["size", "sum"])
        rng = np.random.default_rng(40427)
        idx = rng.integers(len(c), size=(4000, len(c)))
        boot = c["sum"].values[idx].sum(axis=1) / c["size"].values[idx].sum(axis=1)
        low, high = np.quantile(boot, [0.025, 0.975])
        contrasts.append(
            dict(
                panel=name,
                N=len(d),
                clusters=len(c),
                competitor=p,
                strongest=p == best,
                adaptive=wide.adaptive.mean(),
                baseline=wide[p].mean(),
                difference=d.mean(),
                ci_low=low,
                ci_high=high,
                better=(d > 0).sum(),
                worse=(d < 0).sum(),
            )
        )
    if name in ("ABB", "MFCI", "inject", "smallABB", "material"):
        print(name, len(wide), "clusters", len(c), wide.mean().round(4).to_dict())
pd.concat(curves).to_csv(B / "curves.csv", index=False, float_format="%.8g")
table("contrasts.csv", contrasts)
s = df[(df.budget == 10) & (df.regime == "clean")].copy()
s["density_bin"] = pd.cut(
    s.density,
    [-1, 0.1, 0.5, 0.99999, 1.0],
    labels=["low", "mid", "high", "failures_only"],
)
s["fault_bin"] = pd.cut(
    s.faults, [0, 1, 2, 3, 5, float("inf")], labels=["1", "2", "3", "4-5", "6+"]
)
s.groupby(
    ["source", "model", "policy", "density_bin", "fault_bin"],
    observed=True,
    dropna=False,
)[metrics].agg(["mean", "size"]).to_csv(B / "strata.csv", float_format="%.7g")
