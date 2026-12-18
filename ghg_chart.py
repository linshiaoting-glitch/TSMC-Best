"""
ghg_chart.py — Stacked bar chart: Scope 1 / 2 / 3 GHG emissions 2020-2024
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from esg_data import C, YEARS, SCOPE1, SCOPE2, SCOPE3, TOTAL_GHG


def plot_ghg_stacked(ax, show_title=True):
    """
    Draw a stacked bar chart of GHG emissions by scope.

    Parameters
    ----------
    ax         : matplotlib Axes
    show_title : bool — add chart title (disable when compositing)
    """
    x = range(len(YEARS))
    w = 0.56

    ax.bar(x, SCOPE1, w,
           label='Scope 1 (direct)',
           color=C['green'], zorder=3, edgecolor='none')
    ax.bar(x, SCOPE2, w, bottom=SCOPE1,
           label='Scope 2 (market-based)',
           color=C['blue'], zorder=3, edgecolor='none')
    base = [a + b for a, b in zip(SCOPE1, SCOPE2)]
    ax.bar(x, SCOPE3, w, bottom=base,
           label='Scope 3 (partial)',
           color=C['amber'], zorder=3, edgecolor='none')

    ax.set_xticks(range(len(YEARS)))
    ax.set_xticklabels([str(y) for y in YEARS])
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda v, _: f'{v:.0f}M'))
    ax.set_ylabel('tCO₂e (millions)', fontsize=9)
    ax.legend(fontsize=8, framealpha=0, loc='upper left')

    # annotate totals on top of each bar
    for i, t in enumerate(TOTAL_GHG):
        ax.text(i, t + 0.22, f'{t:.1f}M',
                ha='center', va='bottom',
                fontsize=7.5, color=C['gray'])

    if show_title:
        ax.set_title('GHG emissions by scope · 2020–2024 · TSMC',
                     fontsize=11, pad=5)


if __name__ == '__main__':
    fig, ax = plt.subplots(figsize=(7, 4.5))
    plot_ghg_stacked(ax)
    plt.tight_layout()
    plt.savefig('ghg_chart.png')
    print('Saved ghg_chart.png')
