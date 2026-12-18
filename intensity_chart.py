"""
intensity_chart.py -- Carbon intensity bar chart (tCO2e per USD million revenue)
"""

import matplotlib.pyplot as plt
from esg_data import C, YEARS, INTENSITY


def plot_intensity(ax, show_title=True):
    bar_colors = [
        C["blue"] if i == len(YEARS) - 1 else C["blue_mid"]
        for i in range(len(YEARS))
    ]
    bars = ax.bar(YEARS, INTENSITY, color=bar_colors,
                  width=0.6, zorder=3, edgecolor="none")

    for bar, val in zip(bars, INTENSITY):
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 2, str(val),
                ha="center", va="bottom", fontsize=8.5)

    ax.set_ylabel("tCO2e per USD 1M revenue", fontsize=9)
    ax.set_ylim(0, max(INTENSITY) * 1.22)

    pct = round((INTENSITY[-1] - INTENSITY[0]) / INTENSITY[0] * 100)
    arrow = "down" if pct < 0 else "up"
    ax.text(0.97, 0.93, f"{pct:+d}pct since 2020",
            transform=ax.transAxes, ha="right",
            fontsize=9, color=C["green"] if pct < 0 else C["red"],
            fontweight="bold")

    if show_title:
        ax.set_title("Carbon intensity tCO2e per USD 1M revenue TSMC",
                     fontsize=11, pad=5)


if __name__ == "__main__":
    fig, ax = plt.subplots(figsize=(7, 4.5))
    plot_intensity(ax)
    plt.tight_layout()
    plt.savefig("intensity_chart.png")
    print("Saved intensity_chart.png")
