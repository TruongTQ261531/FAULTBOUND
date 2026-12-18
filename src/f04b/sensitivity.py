"""Post-hoc sensitivity to serial dependence and project imbalance."""

import numpy as np
import pandas as pd
from .data import B, table


def pairs(frame):
    return frame[(frame.budget == 10) & (frame.regime == "clean")].pivot(
        index=["cluster", "case", "model"], columns="policy", values="correct"
    )


def stats(df, tx):
    rows = []
    abb = pairs(df[df.source.str.endswith("_all")])
    for comp in ("leverage", "uniform"):
        d = (
            (abb.adaptive - abb[comp])
            .groupby(level=["cluster", "case"])
            .mean()
            .reset_index(name="diff")
        )
        d["cycle"] = d.case.str.split(":").str[-1].astype(int)
        for length in (5, 10, 20):
            rng = np.random.default_rng(40427)
            samples = np.zeros(4000)
            for key, x in d.groupby("cluster"):
                v = x.sort_values("cycle")["diff"].to_numpy()
                starts = rng.integers(
                    len(v), size=(4000, (len(v) + length - 1) // length)
                )
                blocks = (starts[:, :, None] + np.arange(length)) % len(v)
                samples += v[blocks.reshape(4000, -1)[:, : len(v)]].sum(axis=1)
            lo, hi = np.quantile(samples / len(d), [0.025, 0.975])
            rows.append(
                dict(
                    panel="ABB",
                    competitor=comp,
                    statistic=f"circular_{length}",
                    difference=d["diff"].mean(),
                    low=lo,
                    high=hi,
                )
            )
        for name, part in [
            ("MFCI", df[df.source.isin(["bears", "bugswarm", "defects4j"])]),
            ("inject", df[df.source == "inject"]),
            ("transplant", tx),
        ]:
            m = pairs(part)
            y = m.adaptive - m[comp]
            cluster = y.groupby(level="cluster").agg(["sum", "size", "mean"])
            leave = (y.sum() - cluster["sum"]) / (len(y) - cluster["size"])
            rows.append(
                dict(
                    panel=name,
                    competitor=comp,
                    statistic="case_weighted_leave_one_cluster_out_range",
                    difference=y.mean(),
                    low=min(leave),
                    high=max(leave),
                )
            )
            rows.append(
                dict(
                    panel=name,
                    competitor=comp,
                    statistic="equal_cluster_weight_and_cluster_range",
                    difference=cluster["mean"].mean(),
                    low=cluster["mean"].min(),
                    high=cluster["mean"].max(),
                )
            )
    table("dependence.csv", rows)


if __name__ == "__main__":
    stats(pd.read_csv(B / "runs.csv.gz"), pd.read_csv(B / "transplant.csv.gz"))
