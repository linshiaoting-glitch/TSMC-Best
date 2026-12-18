"""
target_bars.py -- Horizontal progress bars: % of 2030 target achieved
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from esg_data import C

TARGET_DATA = [
    ("Renewable electricity  (target 60pct by 2030)",
     14.1 / 60,    "14.1pct of 60pct",  C["blue"]),
    ("Unit GHG reduction  (target minus30pct by 2030)",
     0.02,         "Trending up +19pct off track", C["red"]),
    ("Supplier ISO 14064 verification  (target 100pct)",
     0.90,         "90pct achieved",    C["amber"]),
    ("Supplier energy reduction  (target 1500 GWh)",
     1026 / 1500,  "1026 GWh equal 68pct",   C["purple"]),
    ("Waste recycling rate  (target 100pct)",
     0.97,         "97pct achieved",    C["green"]),
    ("Women in management  (target 18pct by 2030)",
     14.6 / 18,    "14.6pct equal 81pct",    C["teal"]),
]


def plot_target_bars(ax, data=TARGET_DATA, show_title=True):
    labels   = [t[0]            for t in data]
    progress = [min(t[1], 1.0)  for t in data]
    notes    = [t[2]            for t in data]
    colors   = [t[3]            for t in data]
    y = range(len(data))

    ax.barh(y, [1] * len(data), height=0.52,
            color="#EEEEEC", zorder=1)
    ax.barh(y, progress, height=0.52, color=colors, zorder=2)

    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_xlim(0, 1.30)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax.set_xlabel("Percent of target achieved", fontsize=9)

    for i, (p, note, col) in enumerate(zip(progress, notes, colors)):
        ax.text(1.03, i, note, va="center",
                fontsize=7.5, color=col, fontweight="bold")

    if show_title:
        ax.set_title("2030 target and goal tracking TSMC", fontsize=11, pad=5)


if __name__ == "__main__":
    fig, ax = plt.subplots(figsize=(10, 4.2))
    plot_target_bars(ax)
    plt.tight_layout()
    plt.savefig("target_bars.png")
    print("Saved target_bars.png")
