"""
energy_chart.py -- Dual-axis line chart: total energy (GWh) + renewable pct (2019-2024)
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from esg_data import C, YEARS6, ENERGY6, RENEW6


def plot_energy(ax, show_title=True):
    """
    Draw total energy consumption on the left y-axis and
    renewable electricity % on a secondary right y-axis.

    Parameters
    ----------
    ax         : matplotlib Axes
    show_title : bool
    """
    ax.fill_between(YEARS6, ENERGY6, alpha=0.10, color=C["blue"])
    l1, = ax.plot(YEARS6, ENERGY6,
                  color=C["blue"], marker="o", markersize=4,
                  linewidth=1.8, label="Total energy (GWh)")
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda v, _: f"{int(v/1000)}k"))
    ax.set_ylabel("GWh", color=C["blue"], fontsize=9)
    ax.tick_params(axis="y", labelcolor=C["blue"])

    ax2 = ax.twinx()
    l2, = ax2.plot(YEARS6, RENEW6,
                   color=C["green"], linestyle="--",
                   marker="s", markersize=4,
                   linewidth=1.8, label="Renewable pct")
    ax2.set_ylabel("Renewable electricity pct", color=C["green"], fontsize=9)
    ax2.tick_params(axis="y", labelcolor=C["green"])
    ax2.set_ylim(0, 28)
    ax2.spines["right"].set_visible(True)

    ax2.axhline(60, color=C["green"], linewidth=0.8, linestyle=":", alpha=0.5)
    ax2.text(YEARS6[-1] + 0.1, 61, "60pct target", fontsize=7.5,
             color=C["green"], va="bottom", alpha=0.7)

    lines = [l1, l2]
    labels = [l.get_label() for l in lines]
    ax.legend(lines, labels, fontsize=8, framealpha=0, loc="upper left")

    if show_title:
        ax.set_title("Energy consumption and renewable share 2019-2024 TSMC",
                     fontsize=11, pad=5)


if __name__ == "__main__":
    fig, ax = plt.subplots(figsize=(7, 4.5))
    plot_energy(ax)
    plt.tight_layout()
    plt.savefig("energy_chart.png")
    print("Saved energy_chart.png")
