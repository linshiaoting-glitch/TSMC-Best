"""
dashboard.py -- Full TSMC ESG Dashboard (4 x 3 GridSpec layout)
                Composes all chart modules into one publication-ready figure.

Usage
-----
    python dashboard.py                    # saves PNG + PDF to ./output/
    python dashboard.py --show             # also opens interactive window
    python dashboard.py --outdir results   # custom output directory
"""

import argparse
import os
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from esg_data    import C, YEARS
from kpi_cards    import draw_kpi_row
from ghg_chart    import plot_ghg_stacked
from energy_chart import plot_energy
from social_chart import plot_social
from correlation  import plot_correlation_index
from intensity_chart import plot_intensity
from target_bars  import plot_target_bars


def build_dashboard(outdir="output", show=False):
    os.makedirs(outdir, exist_ok=True)

    fig = plt.figure(figsize=(17, 14), facecolor="white")
    gs  = GridSpec(
        4, 3, figure=fig,
        hspace=0.60, wspace=0.40,
        top=0.94, bottom=0.04,
        left=0.06, right=0.97,
    )

    # ── masthead ──────────────────────────────────────────────────────
    fig.text(0.5, 0.975,
             "TSMC ESG Dashboard  |  Reporting Year: 2024",
             ha="center", fontsize=16, fontweight="bold",
             color=C["teal_dk"])
    fig.text(0.5, 0.960,
             "Taiwan Semiconductor Manufacturing Company  "
             "| SAM 503 ESG Analytics  "
             "| Source: TSMC 2024 Sustainability Report (DNV assured)",
             ha="center", fontsize=9, color=C["gray"])

    # ── row 0: four KPI summary cards ────────────────────────────────
    ax_k = [fig.add_subplot(gs[0, c]) for c in range(3)]
    # col 2 is split into two mini-panels by nesting
    draw_kpi_row(
        ax_k,
        labels   = ["Scope 2 emissions (2024)",
                    "Renewable electricity (2024)",
                    "Carbon intensity (2024)"],
        values   = ["10.96M", "14.1pct", "237"],
        subtexts = ["tCO2e  +8pct vs 2023",
                    "Target 60pct by 2030  only 24pct of way there",
                    "tCO2e per USD1M revenue  minus15pct vs 2020"],
        colors   = [C["red"], C["amber"], C["green"]],
    )

    # ── row 1: GHG stacked (wide) | Energy dual-axis ──────────────────
    ax_ghg = fig.add_subplot(gs[1, :2])   # spans columns 0-1
    ax_eng = fig.add_subplot(gs[1, 2])
    plot_ghg_stacked(ax_ghg, show_title=False)
    ax_ghg.set_title("GHG emissions by scope  2020-2024", fontsize=10, pad=4)
    plot_energy(ax_eng, show_title=False)
    ax_eng.set_title("Energy and renewables  2019-2024", fontsize=10, pad=4)

    # ── row 2: Correlation | Intensity | Social ───────────────────────
    ax_corr  = fig.add_subplot(gs[2, 0])
    ax_inten = fig.add_subplot(gs[2, 1])
    ax_soc   = fig.add_subplot(gs[2, 2])
    plot_correlation_index(ax_corr, show_title=False)
    ax_corr.set_title("Revenue vs GHG indexed  2020=100", fontsize=10, pad=4)
    plot_intensity(ax_inten, show_title=False)
    ax_inten.set_title("Carbon intensity  tCO2e per USD1M", fontsize=10, pad=4)
    plot_social(ax_soc, show_title=False)
    ax_soc.set_title("Social metrics  2020-2024", fontsize=10, pad=4)
    for _a in (ax_corr, ax_soc):
        _a.set_xticks(YEARS); _a.set_xticklabels([str(y) for y in YEARS])

    # ── row 3: Target bars (full width) ──────────────────────────────
    ax_tgt = fig.add_subplot(gs[3, :])    # spans all 3 columns
    plot_target_bars(ax_tgt, show_title=False)
    ax_tgt.set_title("2030 target and goal tracking", fontsize=10, pad=4)

    # ── save ──────────────────────────────────────────────────────────
    png_path = os.path.join(outdir, "tsmc_esg_dashboard.png")
    pdf_path = os.path.join(outdir, "tsmc_esg_dashboard.pdf")
    fig.savefig(png_path, dpi=180)
    fig.savefig(pdf_path)
    print("Dashboard saved to: " + png_path + "  and  " + pdf_path)

    if show:
        plt.show()
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate TSMC ESG Dashboard (PNG + PDF)")
    parser.add_argument("--outdir", default="output",
                        help="Output directory (default: ./output)")
    parser.add_argument("--show", action="store_true",
                        help="Open interactive matplotlib window after saving")
    args = parser.parse_args()
    build_dashboard(outdir=args.outdir, show=args.show)
