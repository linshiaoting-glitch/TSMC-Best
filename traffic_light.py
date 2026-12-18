"""
traffic_light.py -- ESG disclosure quality traffic-light grid
"""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from esg_data import C


KPI_DATA = [
    ("Scope 1 and 2",    "green", "Disclosed + DNV assured"),
    ("Board structure",   "green", "Fully disclosed"),
    ("Customer trust",    "green", "96pct (2024)"),
    ("Water withdrawal",  "green", "Disclosed"),
    ("Supplier audits",   "green", "70 audited (2024)"),
    ("TRIR safety",       "green", "0.156 per 1,000"),
    ("Scope 3",           "amber", "Partial categories"),
    ("Women workforce",   "amber", "Management tier only"),
    ("Carbon intensity",  "amber", "Revenue-based only"),
    ("Gender pay gap",    "red",   "Not disclosed"),
    ("CEO pay ratio",     "red",   "Not disclosed"),
    ("Employee turnover", "red",   "Not disclosed"),
]

PALETTE = {
    "green": (C["green_lt"], C["green"]),
    "amber": (C["amber_lt"], C["amber"]),
    "red"  : (C["red_lt"],   C["red"]),
}
ICON = {"green": "v", "amber": "~", "red": "x"}


def plot_traffic_light(ax, kpis=KPI_DATA, n_cols=3):
    n_rows = -(-len(kpis) // n_cols)
    ax.set_xlim(0, n_cols)
    ax.set_ylim(0, n_rows)
    ax.axis("off")

    for i, (label, status, note) in enumerate(kpis):
        col = i % n_cols
        row = n_rows - 1 - i // n_cols
        bg, fg = PALETTE[status]

        ax.add_patch(FancyBboxPatch(
            (col + 0.04, row + 0.08), 0.92, 0.80,
            boxstyle="round,pad=0.02",
            facecolor=bg, edgecolor="none"))

        ax.text(col + 0.15, row + 0.67, ICON[status],
                fontsize=11, color=fg, fontweight="bold", va="center")
        ax.text(col + 0.52, row + 0.57, label,
                fontsize=8, color=fg, ha="center", fontweight="bold")
        ax.text(col + 0.52, row + 0.30, note,
                fontsize=7, color=fg, ha="center", alpha=0.85)


if __name__ == "__main__":
    fig, ax = plt.subplots(figsize=(9, 3.8))
    plot_traffic_light(ax)
    ax.set_title("ESG disclosure quality TSMC 2024", fontsize=11, pad=5)
    plt.tight_layout()
    plt.savefig("traffic_light.png")
    print("Saved traffic_light.png")
