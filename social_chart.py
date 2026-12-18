"""
social_chart.py -- Triple y-axis line chart: employees, training hours, women in mgmt
"""

import matplotlib.pyplot as plt
from esg_data import C, YEARS, EMPLOYEES, TRAIN_HRS, WOMEN_MGMT


def plot_social(ax, show_title=True):
    l1, = ax.plot(YEARS, EMPLOYEES, color=C["purple"],
                  marker="o", markersize=4, linewidth=1.8,
                  label="Employees (k)")
    ax.set_ylabel("Employees (thousands)", color=C["purple"], fontsize=9)
    ax.tick_params(axis="y", labelcolor=C["purple"])
    ax.set_ylim(40, 100)

    ax2 = ax.twinx()
    l2, = ax2.plot(YEARS, TRAIN_HRS, color=C["amber"],
                   linestyle="--", marker="s", markersize=4,
                   linewidth=1.8, label="Training hrs/employee")
    ax2.set_ylabel("Training hours per employee", color=C["amber"], fontsize=9)
    ax2.tick_params(axis="y", labelcolor=C["amber"])
    ax2.spines["right"].set_visible(True)

    ax3 = ax.twinx()
    ax3.spines["right"].set_position(("outward", 60))
    ax3.spines["right"].set_visible(True)
    l3, = ax3.plot(YEARS, WOMEN_MGMT, color=C["teal"],
                   linestyle=":", marker="D", markersize=3.5,
                   linewidth=1.8, label="Women in mgmt pct")
    ax3.set_ylabel("Women in management pct", color=C["teal"], fontsize=9)
    ax3.tick_params(axis="y", labelcolor=C["teal"])
    ax3.set_ylim(10, 22)
    ax3.axhline(18, color=C["teal"], linewidth=0.7, linestyle=":", alpha=0.45)
    ax3.text(YEARS[-1] + 0.08, 18.3, "18pct target", fontsize=7, color=C["teal"], alpha=0.7)

    ax.legend(handles=[l1, l2, l3], fontsize=8, framealpha=0, loc="upper left")

    ax.set_xticks(YEARS); ax.set_xticklabels([str(y) for y in YEARS])

    if show_title:
        ax.set_title("Social metrics 2020-2024 TSMC", fontsize=11, pad=5)


if __name__ == "__main__":
    fig, ax = plt.subplots(figsize=(7, 4.5))
    plot_social(ax)
    plt.tight_layout()
    plt.savefig("social_chart.png")
    print("Saved social_chart.png")
