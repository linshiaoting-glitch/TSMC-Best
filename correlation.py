"""
correlation.py -- Indexed comparison: revenue vs total GHG (2020 = 100)
                  Shades the decoupling gap between the two series.
"""

import matplotlib.pyplot as plt
from esg_data import C, YEARS, REV_IDX, GHG_IDX


def plot_correlation_index(ax, show_title=True):
    ax.plot(YEARS, REV_IDX, color=C["blue"],
            marker="o", markersize=5, linewidth=2.2, label="Revenue")
    ax.plot(YEARS, GHG_IDX, color=C["amber"],
            marker="s", markersize=5, linestyle="--",
            linewidth=2.2, label="Total GHG")

    ax.fill_between(YEARS, REV_IDX, GHG_IDX,
                    where=[r > g for r, g in zip(REV_IDX, GHG_IDX)],
                    alpha=0.09, color=C["blue"], label="Decoupling gap")
    ax.axhline(100, color="#BDBDBD", linewidth=0.8, zorder=0)
    ax.set_ylabel("Index (2020 = 100)", fontsize=9)
    ax.legend(fontsize=8, framealpha=0)

    for y, ri, gi in [(YEARS[-1], REV_IDX[-1], GHG_IDX[-1])]:
        ax.annotate(f"{ri}", (y, ri), xytext=(6, 0),
                    textcoords="offset points",
                    fontsize=8, color=C["blue"], va="center")
        ax.annotate(f"{gi}", (y, gi), xytext=(6, 0),
                    textcoords="offset points",
                    fontsize=8, color=C["amber"], va="center")

    ax.set_xticks(YEARS); ax.set_xticklabels([str(y) for y in YEARS])

    if show_title:
        ax.set_title("Revenue vs GHG indexed 2020=100 TSMC", fontsize=11, pad=5)


if __name__ == "__main__":
    fig, ax = plt.subplots(figsize=(7, 4.5))
    plot_correlation_index(ax)
    plt.tight_layout()
    plt.savefig("correlation.png")
    print("Saved correlation.png")
