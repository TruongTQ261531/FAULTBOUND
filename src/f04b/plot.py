"""Draw the prespecified budget curves, keeping estimands separate."""

from .data import B
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd


def plot():
    df = pd.read_csv(B / "curves.csv")
    ext = pd.read_csv(B / "transplant_curves.csv")
    styles = [
        ("uniform", "Uniform", "#697386", "--", "o"),
        ("anchor", "F04-A anchor", "#B66418", "-.", "s"),
        ("leverage", "Leverage only", "#7849A5", ":", "D"),
        ("adaptive", "Adaptive", "#00736D", "-", "o"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.8))
    fig.subplots_adjust(
        left=0.08, right=0.97, bottom=0.115, top=0.80, hspace=0.55, wspace=0.18
    )
    for ax, (panel, title, sub, top) in zip(
        axes.flat,
        [
            ("ABB", "ABB  /  APFDc", "436 cycles × two simulated assignments", 0.6),
            (
                "MFCI",
                "MFCI-Bench  /  APFD",
                "396 constructed builds · failing tests only",
                0.35,
            ),
            (
                "inject",
                "CPython  /  APFD",
                "46 injected pairs · stable tests incl. passes",
                1,
            ),
            (
                "transplant",
                "Defects4J transplant  /  APFD",
                "289 versions · revealing tests only",
                0.2,
            ),
        ],
    ):
        data = (
            ext
            if panel == "transplant"
            else df[(df.regime == "clean") & (df.panel == panel)]
        )
        for key, label, color, ls, m in styles:
            subdf = data[data.policy == key]
            ax.plot(
                subdf.budget,
                subdf.correct,
                label=label,
                lw=2,
                color=color,
                ls=ls,
                marker=m,
                ms=4,
                markerfacecolor="white" if key != "adaptive" else color,
            )
        ax.set_ylim(0, top)
        if panel == "transplant":
            ax.set_yticks([0, 0.05, 0.10, 0.15, 0.20])
        ax.set_xlim(-0.2, 10.2)
        ax.set_xticks([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors="#394356")
        ax.grid(axis="y", color="#DEE4EC")
        ax.text(
            0,
            1.17,
            title,
            transform=ax.transAxes,
            fontsize=13,
            fontweight="bold",
            color="#12233D",
        )
        ax.text(0, 1.06, sub, transform=ax.transAxes, fontsize=10, color="#45596D")
    fig.suptitle(
        "Correct strict winner certificates by query budget",
        x=0.08,
        ha="left",
        y=0.97,
        fontsize=19,
        fontweight="bold",
        color="#12233D",
    )
    fig.legend(
        *axes[0, 0].get_legend_handles_labels(),
        ncol=4,
        loc="upper left",
        bbox_to_anchor=(0.07, 0.93),
        frameon=False,
        fontsize=11,
    )
    fig.text(
        0.08,
        0.043,
        "Unit-cost requests · truthful answers · ties count as abstentions · different vertical scales across panels",
        fontsize=10,
        color="#45596D",
    )
    fig.savefig(B / "budget.png", dpi=150)


if __name__ == "__main__":
    plot()
