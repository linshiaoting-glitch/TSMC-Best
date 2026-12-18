"""
kpi_cards.py — KPI summary cards (row of metric boxes)
Uses FancyBboxPatch to draw rounded-corner card backgrounds.
"""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from esg_data import C


def draw_kpi_row(ax_list, labels, values, subtexts, colors):
    """
    Render a row of metric summary cards onto provided axes.

    Parameters
    ----------
    ax_list   : list[Axes]   — one Axes per card
    labels    : list[str]    — metric name (top of card)
    values    : list[str]    — bold headline number
    subtexts  : list[str]    — small descriptor below value
    colors    : list[str]    — hex color for the headline value
    """
    for ax, lbl, val, sub, col in zip(ax_list, labels, values, subtexts, colors):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')

        # card background
        ax.add_patch(FancyBboxPatch(
            (0.04, 0.04), 0.92, 0.92,
            boxstyle='round,pad=0.02',
            facecolor=C['gray_lt'],
            edgecolor='#E0E0DE',
            linewidth=0.8,
        ))

        ax.text(0.5, 0.76, lbl,
                ha='center', va='center',
                fontsize=8, color='#757575')
        ax.text(0.5, 0.50, val,
                ha='center', va='center',
                fontsize=17, fontweight='bold', color=col)
        ax.text(0.5, 0.24, sub,
                ha='center', va='center',
                fontsize=7.5, color='#9E9E9E')


# ── standalone demo ────────────────────────────────────────────────────
if __name__ == '__main__':
    fig, axes = plt.subplots(1, 4, figsize=(12, 1.8))
    draw_kpi_row(
        axes,
        labels   = ['Scope 2 emissions', 'Renewable energy',
                    'Women in management', 'Carbon intensity'],
        values   = ['10.96M', '14.1%', '14.6%', '237'],
        subtexts = ['tCO₂e · +8% vs 2023', '2024 · Target 60% by 2030',
                    '2024 · Board: 70% indep.', 'tCO₂e/$M rev · −15% vs 2020'],
        colors   = [C['red'], C['amber'], C['teal'], C['green']],
    )
    plt.tight_layout()
    plt.savefig('kpi_cards.png')
    print('Saved kpi_cards.png')
