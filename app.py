"""
app.py — TSMC ESG Dashboard Flask Web Application
SAM 503 ESG Analytics | Illinois Tech Stuart Business School

Run:
    python app.py               # development server on http://localhost:5000
    python app.py --port 8080   # custom port

Endpoints:
    GET  /                      → HTML dashboard (full page)
    GET  /api/summary           → JSON: KPI summary cards
    GET  /api/ghg               → JSON: GHG by scope 2020-2024
    GET  /api/energy            → JSON: energy & renewable % 2019-2024
    GET  /api/social            → JSON: employees, training, women in mgmt
    GET  /api/correlation       → JSON: revenue vs GHG indexed (2020=100)
    GET  /api/intensity         → JSON: carbon intensity 2020-2024
    GET  /api/targets           → JSON: 2030 target progress
    GET  /api/materiality       → JSON: material ESG issues
    GET  /api/disclosure        → JSON: disclosure quality traffic light
    GET  /charts/<name>.png     → PNG: server-rendered matplotlib chart
    GET  /download/dashboard    → PNG: full composite dashboard
"""

import argparse
import io
import sys
import os
import json

import matplotlib
matplotlib.use("Agg")                      # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyBboxPatch

from flask import Flask, jsonify, send_file, render_template_string

# ── import shared data & chart functions ──────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))
from esg_data import (
    YEARS, YEARS6,
    REVENUE, SCOPE1, SCOPE2, SCOPE3,
    ENERGY, ENERGY6, RENEW_PCT, RENEW6,
    EMPLOYEES, TRAIN_HRS, WOMEN_MGMT,
    TOTAL_GHG, INTENSITY, REV_IDX, GHG_IDX,
    C,
)
from ghg_chart       import plot_ghg_stacked
from energy_chart    import plot_energy
from social_chart    import plot_social
from correlation     import plot_correlation_index
from intensity_chart import plot_intensity
from target_bars     import plot_target_bars
from kpi_cards       import draw_kpi_row

app = Flask(__name__)


# ══════════════════════════════════════════════════════════════════════
# Helpers
# ══════════════════════════════════════════════════════════════════════

def _fig_to_png(fig) -> io.BytesIO:
    """Render a matplotlib Figure to a PNG BytesIO buffer."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return buf


def _chart_response(fig):
    """Return a Flask PNG response from a matplotlib figure."""
    buf = _fig_to_png(fig)
    return send_file(buf, mimetype="image/png",
                     download_name="chart.png")


# ══════════════════════════════════════════════════════════════════════
# JSON API endpoints
# ══════════════════════════════════════════════════════════════════════

@app.route("/api/summary")
def api_summary():
    """Top-line KPI summary — matches the headline cards in the dashboard."""
    return jsonify({
        "reporting_year": 2024,
        "company": "TSMC",
        "assurance": "DNV Business Assurance Co. Ltd.",
        "framework": "GHG Protocol / GRI / SASB / TCFD",
        "kpis": [
            {
                "label": "Revenue",
                "value": 88.0,
                "unit": "USD billions",
                "yoy_change_pct": round((88.0 - 69.3) / 69.3 * 100, 1),
                "source": "TSMC 2024 Annual Report",
            },
            {
                "label": "Scope 2 GHG (market-based)",
                "value": 10.96,
                "unit": "M tCO2e",
                "yoy_change_pct": round((10.96 - 10.19) / 10.19 * 100, 1),
                "source": "TSMC 2024 Sustainability Report",
            },
            {
                "label": "Renewable electricity",
                "value": 14.1,
                "unit": "%",
                "target_2030": 60.0,
                "pct_of_target": round(14.1 / 60.0 * 100, 1),
                "source": "TSMC 2024 Sustainability Report",
            },
            {
                "label": "Carbon intensity",
                "value": INTENSITY[-1],
                "unit": "tCO2e per USD 1M revenue",
                "change_vs_2020_pct": round(
                    (INTENSITY[-1] - INTENSITY[0]) / INTENSITY[0] * 100, 1),
                "source": "Calculated from TSMC 2024 data",
            },
            {
                "label": "Women in management",
                "value": 14.6,
                "unit": "%",
                "target_2030": 18.0,
                "source": "TSMC 2024 Sustainability Report",
            },
            {
                "label": "Employees",
                "value": 84512,
                "unit": "FTE",
                "yoy_change_pct": round((84.5 - 76.5) / 76.5 * 100, 1),
                "source": "TSMC 2024 Annual Report",
            },
        ],
    })


@app.route("/api/ghg")
def api_ghg():
    """GHG emissions by scope 2020-2024."""
    data = []
    for i, yr in enumerate(YEARS):
        data.append({
            "year": yr,
            "scope1_mt": SCOPE1[i],
            "scope2_market_based_mt": SCOPE2[i],
            "scope3_partial_mt": SCOPE3[i],
            "total_mt": round(TOTAL_GHG[i], 2),
        })
    return jsonify({
        "unit": "million tCO2e",
        "scope2_method": "market-based",
        "scope3_note": "partial categories only",
        "assurance": "DNV Business Assurance Co. Ltd.",
        "data": data,
    })


@app.route("/api/energy")
def api_energy():
    """Energy consumption and renewable electricity share 2019-2024."""
    data = []
    for i, yr in enumerate(YEARS6):
        data.append({
            "year": yr,
            "total_energy_gwh": ENERGY6[i],
            "renewable_pct": RENEW6[i],
        })
    return jsonify({
        "energy_unit": "GWh",
        "re100_target_2030_pct": 60,
        "re100_target_2040_pct": 100,
        "data": data,
    })


@app.route("/api/social")
def api_social():
    """Social metrics: employees, training hours, women in management."""
    data = []
    for i, yr in enumerate(YEARS):
        data.append({
            "year": yr,
            "employees_thousands": EMPLOYEES[i],
            "training_hrs_per_employee": TRAIN_HRS[i],
            "women_in_management_pct": WOMEN_MGMT[i],
        })
    return jsonify({
        "targets": {
            "women_in_management_2030_pct": 18,
            "women_in_management_2035_pct": 20,
        },
        "data": data,
    })


@app.route("/api/correlation")
def api_correlation():
    """Revenue vs GHG indexed to 2020=100 — decoupling analysis."""
    data = []
    for i, yr in enumerate(YEARS):
        data.append({
            "year": yr,
            "revenue_usd_bn": REVENUE[i],
            "total_ghg_mt": round(TOTAL_GHG[i], 2),
            "revenue_index_2020_100": REV_IDX[i],
            "ghg_index_2020_100": GHG_IDX[i],
            "carbon_intensity_tco2e_per_m": INTENSITY[i],
        })
    return jsonify({
        "base_year": 2020,
        "insight": (
            "Revenue CAGR +18% vs GHG CAGR +13% (2020-2024). "
            "Carbon intensity fell 15%. Absolute GHG rose +65%. "
            "Partial decoupling confirmed."
        ),
        "data": data,
    })


@app.route("/api/intensity")
def api_intensity():
    """Carbon intensity per USD 1M revenue 2020-2024."""
    data = [{"year": yr, "intensity": INTENSITY[i]}
            for i, yr in enumerate(YEARS)]
    return jsonify({
        "unit": "tCO2e per USD 1M revenue",
        "change_2020_to_2024_pct": round(
            (INTENSITY[-1] - INTENSITY[0]) / INTENSITY[0] * 100, 1),
        "data": data,
    })


@app.route("/api/targets")
def api_targets():
    """2030 target progress for TSMC ESG commitments."""
    targets = [
        {
            "name": "Renewable electricity",
            "target_pct": 60,
            "target_year": 2030,
            "current_value": 14.1,
            "current_unit": "%",
            "progress_pct": round(14.1 / 60 * 100, 1),
            "status": "off_track",
        },
        {
            "name": "Unit GHG reduction vs 2020",
            "target_pct": -30,
            "target_year": 2030,
            "current_change_pct": 19,
            "progress_pct": 2,
            "status": "off_track",
            "note": "Moving in wrong direction — +19% vs target -30%",
        },
        {
            "name": "Supplier ISO 14064 verification",
            "target_pct": 100,
            "target_year": 2030,
            "current_value": 90,
            "progress_pct": 90,
            "status": "on_track",
        },
        {
            "name": "Supplier energy reduction",
            "target_gwh": 1500,
            "target_year": 2030,
            "current_gwh": 1026,
            "progress_pct": round(1026 / 1500 * 100, 1),
            "status": "on_track",
        },
        {
            "name": "Waste recycling rate",
            "target_pct": 100,
            "target_year": 2030,
            "current_value": 97,
            "progress_pct": 97,
            "status": "on_track",
        },
        {
            "name": "Women in management",
            "target_pct": 18,
            "target_year": 2030,
            "current_value": 14.6,
            "progress_pct": round(14.6 / 18 * 100, 1),
            "status": "on_track",
        },
    ]
    return jsonify({"targets": targets})


@app.route("/api/materiality")
def api_materiality():
    """Material ESG issues from TSMC TDDM analysis 2024."""
    issues = [
        {"rank": 1, "issue": "Climate and energy",
         "priority": "high",
         "in_dashboard": True,
         "data_point": "14.1% renewable vs 60% target; Scope 2 +47% since 2020"},
        {"rank": 2, "issue": "Innovation management",
         "priority": "high",
         "in_dashboard": False,
         "data_point": "R&D spend USD 6.36B (7.1% of revenue)"},
        {"rank": 3, "issue": "Talent attraction and retention",
         "priority": "high",
         "in_dashboard": True,
         "data_point": "84,512 employees; training 100.5 hrs/employee"},
        {"rank": 4, "issue": "Sustainable supply chain",
         "priority": "high",
         "in_dashboard": True,
         "data_point": "70 significant suppliers audited; Scope 3 Cat 1 partial"},
        {"rank": 5, "issue": "Water stewardship",
         "priority": "high",
         "in_dashboard": False,
         "data_point": "5M m3 restored in Kumamoto 2024; Arizona water risk"},
        {"rank": 6, "issue": "Circular resources",
         "priority": "medium",
         "in_dashboard": True,
         "data_point": "97% waste recycling rate"},
        {"rank": 7, "issue": "Occupational safety",
         "priority": "medium",
         "in_dashboard": True,
         "data_point": "TRIR 0.156 per 1,000 employees"},
        {"rank": 8, "issue": "Inclusive workplace",
         "priority": "medium",
         "in_dashboard": True,
         "data_point": "14.6% women in management; Inclusion Champion Program"},
        {"rank": 9, "issue": "Air pollution control",
         "priority": "medium",
         "in_dashboard": False,
         "data_point": "VOC reduction 99%; NOx reduced 40%"},
        {"rank": 10, "issue": "Product quality",
         "priority": "lower",
         "in_dashboard": False,
         "data_point": "Zero product recalls 2024"},
        {"rank": 11, "issue": "Customer relations",
         "priority": "lower",
         "in_dashboard": False,
         "data_point": "96% customer trust and satisfaction"},
        {"rank": 12, "issue": "Social impact",
         "priority": "lower",
         "in_dashboard": False,
         "data_point": "NT$2.44B social investment; 1.39M beneficiaries"},
    ]
    return jsonify({
        "methodology": "TDDM Dynamic and Double Materiality Analysis",
        "stakeholders_surveyed": 1693,
        "board_reporting": "quarterly",
        "issues": issues,
    })


@app.route("/api/disclosure")
def api_disclosure():
    """ESG disclosure quality traffic light — 12 KPIs."""
    kpis = [
        {"kpi": "Scope 1 and 2 emissions",  "status": "green", "detail": "Disclosed and DNV assured"},
        {"kpi": "Board structure",           "status": "green", "detail": "Fully disclosed"},
        {"kpi": "Customer trust",            "status": "green", "detail": "96% (2024)"},
        {"kpi": "Water withdrawal",          "status": "green", "detail": "Disclosed at facility level"},
        {"kpi": "Supplier audits",           "status": "green", "detail": "70 audited (100%)"},
        {"kpi": "TRIR safety",               "status": "green", "detail": "0.156 per 1,000 employees"},
        {"kpi": "Scope 3 emissions",         "status": "amber", "detail": "Partial categories only"},
        {"kpi": "Women in workforce",        "status": "amber", "detail": "Management tier only"},
        {"kpi": "Carbon intensity",          "status": "amber", "detail": "Revenue-based only"},
        {"kpi": "Gender pay gap",            "status": "red",   "detail": "Not disclosed"},
        {"kpi": "CEO pay ratio",             "status": "red",   "detail": "Not disclosed"},
        {"kpi": "Employee turnover",         "status": "red",   "detail": "Not disclosed"},
    ]
    counts = {"green": 0, "amber": 0, "red": 0}
    for k in kpis:
        counts[k["status"]] += 1
    return jsonify({
        "total_kpis": len(kpis),
        "counts": counts,
        "overall_score": round(
            (counts["green"] * 100 + counts["amber"] * 60) / len(kpis), 1),
        "kpis": kpis,
    })


# ══════════════════════════════════════════════════════════════════════
# PNG chart endpoints
# ══════════════════════════════════════════════════════════════════════

CHART_MAP = {
    "ghg":         (plot_ghg_stacked,       (8, 5)),
    "energy":      (plot_energy,            (8, 5)),
    "social":      (plot_social,            (9, 5)),
    "correlation": (plot_correlation_index, (8, 5)),
    "intensity":   (plot_intensity,         (8, 5)),
    "targets":     (plot_target_bars,       (11, 5)),
}


@app.route("/charts/<name>.png")
def chart_png(name):
    """Render and return a named chart as PNG."""
    if name not in CHART_MAP:
        available = list(CHART_MAP.keys())
        return jsonify({"error": f"Unknown chart '{name}'",
                        "available": available}), 404

    fn, figsize = CHART_MAP[name]
    fig, ax = plt.subplots(figsize=figsize)
    fn(ax)
    plt.tight_layout()
    return _chart_response(fig)


@app.route("/download/dashboard")
def download_dashboard():
    """Render and return the full composite dashboard as PNG."""
    fig = plt.figure(figsize=(17, 14), facecolor="white")
    gs  = GridSpec(4, 3, figure=fig,
                   hspace=0.58, wspace=0.40,
                   top=0.93, bottom=0.05,
                   left=0.06, right=0.97)

    fig.text(0.5, 0.972,
             "TSMC ESG Dashboard  |  Reporting Year: 2024",
             ha="center", fontsize=15, fontweight="bold",
             color=C["teal_dk"])
    fig.text(0.5, 0.957,
             "Taiwan Semiconductor Manufacturing Company  |  SAM 503 ESG Analytics  "
             "|  Source: TSMC 2024 Sustainability Report (DNV assured)",
             ha="center", fontsize=9, color=C["gray"])

    # row 0 — KPI cards
    ax_k = [fig.add_subplot(gs[0, c]) for c in range(3)]
    draw_kpi_row(
        ax_k,
        labels   = ["Scope 2 emissions (2024)",
                    "Renewable electricity (2024)",
                    "Carbon intensity (2024)"],
        values   = ["10.96M", "14.1%", "237"],
        subtexts = ["tCO2e  +8% vs 2023",
                    "Target 60% by 2030  only 24% of way there",
                    "tCO2e per USD1M  -15% vs 2020"],
        colors   = [C["red"], C["amber"], C["green"]],
    )

    # row 1 — GHG stacked + energy
    ax_ghg = fig.add_subplot(gs[1, :2])
    ax_eng = fig.add_subplot(gs[1, 2])
    plot_ghg_stacked(ax_ghg, show_title=False)
    ax_ghg.set_title("GHG emissions by scope  2020-2024", fontsize=10, pad=4)
    plot_energy(ax_eng, show_title=False)
    ax_eng.set_title("Energy and renewables  2019-2024", fontsize=10, pad=4)

    # row 2 — correlation + intensity + social
    ax_corr  = fig.add_subplot(gs[2, 0])
    ax_inten = fig.add_subplot(gs[2, 1])
    ax_soc   = fig.add_subplot(gs[2, 2])
    plot_correlation_index(ax_corr,  show_title=False)
    ax_corr.set_title("Revenue vs GHG indexed  2020=100", fontsize=10, pad=4)
    plot_intensity(ax_inten, show_title=False)
    ax_inten.set_title("Carbon intensity  tCO2e per USD1M", fontsize=10, pad=4)
    plot_social(ax_soc, show_title=False)
    ax_soc.set_title("Social metrics  2020-2024", fontsize=10, pad=4)

    # row 3 — target bars full width
    ax_tgt = fig.add_subplot(gs[3, :])
    plot_target_bars(ax_tgt, show_title=False)
    ax_tgt.set_title("2030 target and goal tracking", fontsize=10, pad=4)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    buf = _fig_to_png(fig)
    return send_file(buf, mimetype="image/png",
                     download_name="tsmc_esg_dashboard_2024.png",
                     as_attachment=True)


# ══════════════════════════════════════════════════════════════════════
# HTML dashboard (full-page, self-contained)
# ══════════════════════════════════════════════════════════════════════

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>TSMC ESG Dashboard 2024</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#fff;--bg2:#f5f5f4;--text:#1a1a18;--text2:#5f5e5a;--text3:#9e9d96;
  --border:rgba(0,0,0,0.08);--teal:#0F6E56;--teal-lt:#E0F2F1;--teal-dk:#004D40;
  --green:#3B6D11;--green-lt:#EAF3DE;--blue:#185FA5;--blue-lt:#E6F1FB;
  --amber:#854F0B;--amber-lt:#FAEEDA;--red:#A32D2D;--red-lt:#FCEBEB;
  --pur:#534AB7;--r:8px;--rl:12px
}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;
     background:var(--bg);color:var(--text);font-size:14px;line-height:1.5}
.masthead{background:var(--teal-dk);color:#fff;padding:1.4rem 2rem}
.masthead h1{font-size:21px;font-weight:600}
.masthead .sub{font-size:12px;opacity:.7;margin-top:3px}
.badge{display:inline-block;background:#fff;color:var(--teal-dk);
       font-size:12px;font-weight:700;padding:3px 12px;border-radius:99px;
       margin-top:10px}
.meta{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px}
.mp{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);
    border-radius:99px;padding:3px 11px;font-size:11px}
.page{max-width:1080px;margin:0 auto;padding:0 1.5rem 3rem}
.pillbar{display:flex;gap:7px;flex-wrap:wrap;padding:1.2rem 0 .8rem}
.pill{padding:5px 15px;border-radius:99px;font-size:12px;cursor:pointer;
      border:.5px solid rgba(0,0,0,.2);background:transparent;color:var(--text2);
      font-family:inherit;transition:all .15s}
.pill:hover{background:var(--bg2)}
.pill.on{background:var(--teal-lt);color:var(--teal-dk);border-color:var(--teal)}
.kpi-strip{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-bottom:1.4rem}
.kpi{background:var(--bg2);border-radius:var(--r);padding:.85rem 1rem}
.kpi .lbl{font-size:11px;color:var(--text2);margin-bottom:5px}
.kpi .val{font-size:22px;font-weight:700;line-height:1.1}
.kpi .chg{font-size:11px;margin-top:4px}
.kpi .src{font-size:10px;color:var(--text3);margin-top:2px}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-bottom:1.4rem}
.card{background:var(--bg);border:.5px solid var(--border);
      border-radius:var(--rl);padding:1.1rem 1.2rem}
.card-title{font-size:13px;font-weight:600;margin-bottom:2px}
.card-sub{font-size:11px;color:var(--text3);margin-bottom:10px}
.full{grid-column:1/-1}
.legend{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:8px}
.legend span{display:flex;align-items:center;gap:5px;font-size:11px;color:var(--text2)}
.legend i{width:10px;height:10px;border-radius:2px;flex-shrink:0}
.story{border-left:3px solid var(--teal);padding:.7rem .95rem;
       border-radius:0 var(--r) var(--r) 0;background:var(--teal-lt);margin-top:10px}
.story h4{font-size:11px;font-weight:700;color:var(--teal-dk);
          text-transform:uppercase;letter-spacing:.5px;margin-bottom:.3rem}
.story p{font-size:12px;color:var(--text2);line-height:1.55}
.ch{border-left-color:var(--red);background:var(--red-lt)}
.ch h4{color:var(--red)}
.re{border-left-color:var(--green);background:var(--green-lt)}
.re h4{color:var(--green)}
.wn{border-left-color:var(--amber);background:var(--amber-lt)}
.wn h4{color:var(--amber)}
.tl-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.tl{border-radius:var(--r);padding:7px 9px}
.tl .nm{font-size:11px;font-weight:600}
.tl .st{font-size:10px;margin-top:2px;opacity:.85}
.g{background:var(--green-lt);color:var(--green)}
.a{background:var(--amber-lt);color:var(--amber)}
.r{background:var(--red-lt);color:var(--red)}
.br{margin-bottom:9px}
.blbl{display:flex;justify-content:space-between;font-size:11.5px;color:var(--text2);margin-bottom:3px}
.bbg{height:9px;background:var(--bg2);border-radius:4px;overflow:hidden}
.bfill{height:100%;border-radius:4px}
.mat-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:10px 0}
.mi{border-radius:var(--r);padding:8px 10px}
.mi .t{font-size:12px;font-weight:600}
.mi .d{font-size:10.5px;margin-top:2px;opacity:.85}
.mh{background:var(--red-lt);color:var(--red)}
.mm{background:var(--amber-lt);color:var(--amber)}
.ml{background:var(--teal-lt);color:var(--teal-dk)}
.api-box{background:var(--bg2);border-radius:var(--r);padding:1rem 1.2rem;margin-top:1rem}
.api-box code{font-family:monospace;font-size:12px;color:var(--teal)}
.api-row{display:flex;align-items:baseline;gap:8px;padding:4px 0;
         border-bottom:.5px solid var(--border)}
.api-row:last-child{border-bottom:none}
.method{font-size:10px;font-weight:700;color:#fff;background:var(--blue);
        padding:1px 7px;border-radius:3px}
.footer{font-size:11px;color:var(--text3);margin-top:2rem;
        padding-top:1rem;border-top:.5px solid var(--border)}
a.dl-btn{display:inline-block;margin-top:1rem;padding:7px 18px;
         background:var(--teal-dk);color:#fff;border-radius:var(--r);
         font-size:13px;text-decoration:none}
a.dl-btn:hover{opacity:.88}
</style>
</head>
<body>

<div class="masthead">
  <div style="max-width:1080px;margin:0 auto">
    <div style="display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:10px">
      <div>
        <h1>TSMC ESG Dashboard</h1>
        <div class="sub">Taiwan Semiconductor Manufacturing Company &nbsp;·&nbsp; SAM 503 ESG Analytics &nbsp;·&nbsp; Illinois Tech Stuart Business School</div>
      </div>
      <span class="badge">Reporting Year: 2024</span>
    </div>
    <div class="meta">
      <span class="mp"><b>Assurance:</b> DNV Business Assurance Co. Ltd.</span>
      <span class="mp"><b>Framework:</b> GHG Protocol / GRI / SASB / TCFD</span>
      <span class="mp"><b>Revenue:</b> $88.0 B USD</span>
      <span class="mp"><b>Employees:</b> 84,512</span>
    </div>
  </div>
</div>

<div class="page">
<div class="pillbar">
  <button class="pill on" onclick="tab('all',this)">All pillars</button>
  <button class="pill" onclick="tab('e',this)">Environmental</button>
  <button class="pill" onclick="tab('s',this)">Social</button>
  <button class="pill" onclick="tab('g',this)">Governance</button>
  <button class="pill" onclick="tab('corr',this)">GHG &amp; Revenue</button>
  <button class="pill" onclick="tab('mat',this)">Materiality</button>
  <button class="pill" onclick="tab('api',this)">API</button>
</div>

<!-- KPI strip -->
<div class="kpi-strip" id="main-kpis">
  <div class="kpi">
    <div class="lbl">Scope 2 GHG (market-based)</div>
    <div class="val" style="color:var(--red)">10.96M</div>
    <div class="chg" style="color:var(--red)">&#9650; +8% vs 2023 · largest emission source</div>
    <div class="src">tCO₂e · TSMC 2024 Sustainability Report</div>
  </div>
  <div class="kpi">
    <div class="lbl">Renewable electricity share</div>
    <div class="val" style="color:var(--amber)">14.1%</div>
    <div class="chg" style="color:var(--amber)">Target 60% by 2030 — only 23.5% of goal reached</div>
    <div class="src">% of total electricity · RE100 member since 2020</div>
  </div>
  <div class="kpi">
    <div class="lbl">Women in management</div>
    <div class="val" style="color:var(--teal)">14.6%</div>
    <div class="chg" style="color:var(--green)">&#9650; +0.5pp vs 2023 · target 18% by 2030</div>
    <div class="src">% of all managers · Board independence: 70%</div>
  </div>
  <div class="kpi">
    <div class="lbl">Carbon intensity (S1+S2+S3)</div>
    <div class="val" style="color:var(--green)">237</div>
    <div class="chg" style="color:var(--green)">&#9660; −15% vs 2020 · partial decoupling</div>
    <div class="src">tCO₂e per $1M revenue · 2020 base: 278</div>
  </div>
</div>

<!-- MAIN CHARTS -->
<div class="grid" id="main-charts">
  <div class="card" id="c-e1">
    <div class="card-title">GHG emissions by scope · 2020–2024</div>
    <div class="card-sub">Million tCO₂e · market-based Scope 2 · Scope 3 partial · source: TSMC Sustainability Reports (DNV)</div>
    <div class="legend">
      <span><i style="background:#3B6D11"></i>Scope 1</span>
      <span><i style="background:#185FA5"></i>Scope 2 (MB)</span>
      <span><i style="background:#BA7517"></i>Scope 3 (partial)</span>
    </div>
    <div style="position:relative;height:200px"><canvas id="ghgChart"></canvas></div>
    <div class="story ch">
      <h4>Challenge — absolute emissions rising</h4>
      <p>Scope 2 electricity grew +47% from 2020–2024, driven by fab expansion for advanced nodes (3nm, 2nm). Total absolute GHG rose +65% — structurally at odds with the −30% per-unit target trajectory.</p>
    </div>
  </div>

  <div class="card" id="c-e2">
    <div class="card-title">Energy consumption &amp; renewable share · 2019–2024</div>
    <div class="card-sub">Total GWh (left axis) · % renewable electricity (right axis) · 2030 RE100 target: 60%</div>
    <div class="legend">
      <span><i style="background:#185FA5"></i>Total energy</span>
      <span><i style="background:#3B6D11"></i>Renewable %</span>
    </div>
    <div style="position:relative;height:200px"><canvas id="energyChart"></canvas></div>
    <div class="story wn">
      <h4>Key insight — widening supply gap</h4>
      <p>Energy demand grew +45% in five years while renewable share rose from 0% to only 14.1%. The gap between consumption growth and green supply widens every year — a structural risk to the 2030 RE100 milestone.</p>
    </div>
  </div>

  <div class="card" id="c-s">
    <div class="card-title">Social metrics · 2020–2024</div>
    <div class="card-sub">Employees (k) · training hrs/employee · women in management %</div>
    <div class="legend">
      <span><i style="background:#534AB7"></i>Employees (k)</span>
      <span><i style="background:#BA7517"></i>Training hrs</span>
      <span><i style="background:#D85A30"></i>Women in mgmt %</span>
    </div>
    <div style="position:relative;height:200px"><canvas id="socialChart"></canvas></div>
    <div class="story re">
      <h4>Positive signal — training investment</h4>
      <p>Training hours doubled from 49 → 100.5 hrs/employee — a leading indicator of retention. Headcount grew +49% to 84,512, supporting expansion across US, Japan, and Germany.</p>
    </div>
  </div>

  <div class="card" id="c-g">
    <div class="card-title">Disclosure quality · 2024</div>
    <div class="card-sub">38 KPIs assessed · verified by DNV Business Assurance Co. Ltd. · 6 green · 3 amber · 3 red</div>
    <div class="tl-grid" style="margin-bottom:10px">
      <div class="tl g"><div class="nm">Scope 1 &amp; 2</div><div class="st">Disclosed + verified</div></div>
      <div class="tl g"><div class="nm">Board structure</div><div class="st">Fully disclosed</div></div>
      <div class="tl g"><div class="nm">Customer trust</div><div class="st">96% (2024)</div></div>
      <div class="tl g"><div class="nm">Water withdrawal</div><div class="st">Disclosed</div></div>
      <div class="tl g"><div class="nm">TRIR safety</div><div class="st">0.156 per 1,000</div></div>
      <div class="tl g"><div class="nm">Supplier audits</div><div class="st">70 audited (100%)</div></div>
      <div class="tl a"><div class="nm">Scope 3</div><div class="st">Partial categories</div></div>
      <div class="tl a"><div class="nm">Women workforce</div><div class="st">Mgmt tier only</div></div>
      <div class="tl a"><div class="nm">Carbon intensity</div><div class="st">Revenue-based only</div></div>
      <div class="tl r"><div class="nm">Gender pay gap</div><div class="st">Not disclosed</div></div>
      <div class="tl r"><div class="nm">CEO pay ratio</div><div class="st">Not disclosed</div></div>
      <div class="tl r"><div class="nm">Employee turnover</div><div class="st">Not disclosed</div></div>
    </div>
    <div class="story ch">
      <h4>Disclosure gap — DJSI risk</h4>
      <p>Three governance KPIs — gender pay gap, CEO pay ratio, voluntary turnover — remain undisclosed. Standard expectations for DJSI World Index members and MSCI AAA-rated companies.</p>
    </div>
  </div>

  <div class="card full" id="c-target">
    <div class="card-title">2030 target &amp; goal tracking</div>
    <div class="card-sub">Progress as of 2024 · source: TSMC 2024 Sustainability Report</div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:0 2rem">
      <div>
        <div class="br"><div class="blbl"><span>Renewable electricity (target 60% by 2030)</span><span style="color:var(--amber)">14.1% — 24%</span></div><div class="bbg"><div class="bfill" style="width:23.5%;background:#185FA5"></div></div></div>
        <div class="br"><div class="blbl"><span>Unit GHG reduction vs 2020 (target −30%)</span><span style="color:var(--red)">+19% — off track</span></div><div class="bbg"><div class="bfill" style="width:3%;background:#A32D2D"></div></div></div>
        <div class="br"><div class="blbl"><span>Supplier ISO 14064 verification (target 100%)</span><span style="color:var(--amber)">90% — 90%</span></div><div class="bbg"><div class="bfill" style="width:90%;background:#BA7517"></div></div></div>
      </div>
      <div>
        <div class="br"><div class="blbl"><span>Supplier energy reduction (target 1,500 GWh)</span><span style="color:var(--pur)">1,026 GWh — 68%</span></div><div class="bbg"><div class="bfill" style="width:68%;background:#534AB7"></div></div></div>
        <div class="br"><div class="blbl"><span>Waste recycling rate (target 100%)</span><span style="color:var(--green)">97% — on track</span></div><div class="bbg"><div class="bfill" style="width:97%;background:#3B6D11"></div></div></div>
        <div class="br"><div class="blbl"><span>Women in management (target 18% by 2030)</span><span style="color:var(--teal)">14.6% — 81%</span></div><div class="bbg"><div class="bfill" style="width:81%;background:#0F6E56"></div></div></div>
      </div>
    </div>
    <div class="story ch">
      <h4>Critical miss — unit GHG emissions moving the wrong way</h4>
      <p>The per-unit GHG target (−30% vs 2020 by 2030) is the most critical off-track item. In 2024 the metric moved in the wrong direction (+19%), because new advanced-node fabs (3nm, 2nm) consume disproportionately more energy per wafer during ramp-up. Without accelerating renewable procurement this target is structurally unachievable.</p>
    </div>
  </div>
</div>

<!-- CORRELATION SECTION -->
<div id="corr-section" style="display:none">
  <div class="grid">
    <div class="card">
      <div class="card-title">Revenue vs total GHG — indexed · 2020 = 100</div>
      <div class="card-sub">Revenue grew ~2× faster than emissions — relative but not absolute decoupling</div>
      <div class="legend"><span><i style="background:#185FA5"></i>Revenue</span><span><i style="background:#BA7517"></i>Total GHG</span></div>
      <div style="position:relative;height:210px"><canvas id="indexChart"></canvas></div>
      <div class="story wn">
        <h4>Partial decoupling — the core narrative</h4>
        <p>Revenue CAGR +18% vs GHG CAGR +13% (2020–2024). Carbon intensity fell 15%. Absolute emissions still rose +65%. The SBTi 1.5°C pathway requires absolute cuts starting 2025 — relative gains alone will not suffice.</p>
      </div>
    </div>
    <div class="card">
      <div class="card-title">Carbon intensity · tCO₂e per $1M revenue · 2020–2024</div>
      <div class="card-sub">Declining trend shows improving efficiency per dollar of output</div>
      <div style="position:relative;height:210px"><canvas id="intensityChart"></canvas></div>
      <div class="story re">
        <h4>Recommendation — hardwire an absolute ceiling</h4>
        <p>Set a Board-approved Scope 1+2 absolute cap at 2024 levels (~11.1M tCO₂e). Pair intensity as a Board KPI tied to executive compensation via the existing TSI framework.</p>
      </div>
    </div>
    <div class="card full">
      <div class="card-title">Scope breakdown vs revenue — 2020–2024</div>
      <div class="card-sub">Stacked tCO₂e (left) · revenue $B (right) · Scope 2 = 52% of total</div>
      <div class="legend"><span><i style="background:#3B6D11"></i>Scope 1</span><span><i style="background:#185FA5"></i>Scope 2</span><span><i style="background:#BA7517"></i>Scope 3</span><span><i style="background:#534AB7"></i>Revenue</span></div>
      <div style="position:relative;height:240px"><canvas id="scopeRevChart"></canvas></div>
      <div class="story ch">
        <h4>The electricity problem</h4>
        <p>Scope 2 electricity is 52% of total GHG and growing fastest — +47% since 2020 to 10.96M tCO₂e. This single driver will prevent TSMC meeting any 2030 climate target unless renewable procurement accelerates from 14.1% to ≥60%. TSMC has signed 2.9 GW of PPAs; it needs an estimated 15 GW.</p>
      </div>
    </div>
  </div>
</div>

<!-- MATERIALITY SECTION -->
<div id="mat-section" style="display:none">
  <div class="grid">
    <div class="card full">
      <div class="card-title">Material ESG issues · TSMC 2024</div>
      <div class="card-sub">TDDM Dynamic and Double Materiality analysis · 1,693 stakeholders surveyed · reported to Board quarterly</div>
      <div class="mat-grid">
        <div class="mi mh"><div class="t">Climate &amp; Energy</div><div class="d">RE100 gap is existential for SBTi. 14.1% vs 60% target.</div></div>
        <div class="mi mh"><div class="t">Innovation Management</div><div class="d">Technology leadership drives revenue; linked to 3nm/2nm roadmap.</div></div>
        <div class="mi mh"><div class="t">Talent &amp; Retention</div><div class="d">84,512 employees in 51 nationalities. Global expansion risk.</div></div>
        <div class="mi mh"><div class="t">Sustainable Supply Chain</div><div class="d">Scope 3 Cat 1 = largest undisclosed source. 70 suppliers audited.</div></div>
        <div class="mi mh"><div class="t">Water Stewardship</div><div class="d">Arizona and Japan fab expansions face physical water risk.</div></div>
        <div class="mi mm"><div class="t">Circular Resources</div><div class="d">97% recycling rate. Zero Waste Mfg. Center opened 2024.</div></div>
        <div class="mi mm"><div class="t">Occupational Safety</div><div class="d">TRIR 0.156 per 1,000. Construction fatality review underway.</div></div>
        <div class="mi mm"><div class="t">Inclusive Workplace</div><div class="d">14.6% women in mgmt. 149,565 Inclusion Champion participants.</div></div>
        <div class="mi mm"><div class="t">Air Pollution Control</div><div class="d">VOC −99%. NOx −40% with new low-temperature combustion.</div></div>
        <div class="mi ml"><div class="t">Product Quality</div><div class="d">Zero recalls 2024. 292 new testing methods introduced.</div></div>
        <div class="mi ml"><div class="t">Customer Relations</div><div class="d">96% trust rate. 522 customers, 288 process technologies.</div></div>
        <div class="mi ml"><div class="t">Social Impact</div><div class="d">NT$2.44B invested. 1.39M beneficiaries. SDG 4, 7, 9 focus.</div></div>
      </div>
    </div>
    <div class="card">
      <div class="card-title">Strategic challenges</div>
      <div class="card-sub">Key ESG risks from data analysis</div>
      <div class="story ch"><h4>1 — Electricity decarbonization speed</h4><p>Energy demand +8%/year. Renewables at 14.1% vs 60% target. Gap requires adding ~4 GW new PPA annually — TSMC has signed only 2.9 GW to date.</p></div>
      <div class="story ch"><h4>2 — Scope 3 opacity</h4><p>Only partial categories disclosed. Bloomberg/CDP estimates total S3 at ~15.1M tCO₂e — nearly equal to S1+S2 combined. SBTi requires full boundary reporting by 2026.</p></div>
      <div class="story ch"><h4>3 — Governance gaps</h4><p>Gender pay gap, CEO pay ratio, and full turnover undisclosed. DJSI World and MSCI AAA both flag these as "improvement required" for 2025 re-assessment.</p></div>
      <div class="story ch"><h4>4 — Water in Arizona &amp; Japan</h4><p>New fabs in water-stressed Arizona and Kumamoto (groundwater dependent) create physical climate risk. TSMC restored 5M m³ in Kumamoto 2024 — positive but not yet systematic.</p></div>
    </div>
    <div class="card">
      <div class="card-title">Recommendations</div>
      <div class="card-sub">Data-driven actions to close the gap</div>
      <div class="story re"><h4>1 — Accelerate RE PPA plan</h4><p>Publish annual PPA addition target ≥4 GW/year and on-site solar maximization across all Taiwan fabs by 2026. Current trajectory reaches ~22% renewable by 2030.</p></div>
      <div class="story re"><h4>2 — Full Scope 3 by 2026</h4><p>Categorize all 15 GHG Protocol categories. Anchor the S3 narrative around Cat 11: "4.28 kWh saved per kWh produced" is a powerful differentiator.</p></div>
      <div class="story re"><h4>3 — Close governance gaps</h4><p>Disclose adjusted gender pay gap, CEO-to-median ratio, and voluntary turnover in the 2025 report. Already tracked internally — disclosure is a policy decision only.</p></div>
      <div class="story re"><h4>4 — Hardwire absolute GHG ceiling</h4><p>Set a Board-approved Scope 1+2 cap at 2024 levels (~11.1M tCO₂e). Forces new fabs to be built with renewables from day one. Sends credible SBTi signal.</p></div>
    </div>
  </div>
</div>

<!-- API REFERENCE -->
<div id="api-section" style="display:none">
  <div class="card full">
    <div class="card-title">REST API reference</div>
    <div class="card-sub">All endpoints return JSON. Chart endpoints return PNG. No authentication required on localhost.</div>
    <div class="api-box">
      <div class="api-row"><span class="method">GET</span><code>/api/summary</code><span style="font-size:12px;color:var(--text2);margin-left:8px">Top-line KPI summary — year, revenue, GHG, renewable %, intensity</span></div>
      <div class="api-row"><span class="method">GET</span><code>/api/ghg</code><span style="font-size:12px;color:var(--text2);margin-left:8px">GHG by scope 2020–2024 (M tCO₂e)</span></div>
      <div class="api-row"><span class="method">GET</span><code>/api/energy</code><span style="font-size:12px;color:var(--text2);margin-left:8px">Energy consumption + renewable % 2019–2024</span></div>
      <div class="api-row"><span class="method">GET</span><code>/api/social</code><span style="font-size:12px;color:var(--text2);margin-left:8px">Employees, training hours, women in management</span></div>
      <div class="api-row"><span class="method">GET</span><code>/api/correlation</code><span style="font-size:12px;color:var(--text2);margin-left:8px">Revenue vs GHG indexed (2020=100) + intensity</span></div>
      <div class="api-row"><span class="method">GET</span><code>/api/intensity</code><span style="font-size:12px;color:var(--text2);margin-left:8px">Carbon intensity tCO₂e per $1M revenue</span></div>
      <div class="api-row"><span class="method">GET</span><code>/api/targets</code><span style="font-size:12px;color:var(--text2);margin-left:8px">2030 target progress (% achieved per goal)</span></div>
      <div class="api-row"><span class="method">GET</span><code>/api/materiality</code><span style="font-size:12px;color:var(--text2);margin-left:8px">12 material ESG issues from TDDM analysis</span></div>
      <div class="api-row"><span class="method">GET</span><code>/api/disclosure</code><span style="font-size:12px;color:var(--text2);margin-left:8px">Disclosure quality traffic light + overall score</span></div>
      <div class="api-row"><span class="method">GET</span><code>/charts/ghg.png</code><span style="font-size:12px;color:var(--text2);margin-left:8px">Matplotlib chart PNG — also: energy, social, correlation, intensity, targets</span></div>
      <div class="api-row"><span class="method">GET</span><code>/download/dashboard</code><span style="font-size:12px;color:var(--text2);margin-left:8px">Full composite dashboard PNG (download)</span></div>
    </div>
    <a class="dl-btn" href="/download/dashboard">Download full dashboard PNG</a>
  </div>
</div>

<div class="footer">
  Data sources: TSMC 2022, 2023 &amp; 2024 Sustainability Reports (DNV assured) · Annual Reports (SEC Form 20-F) ·
  SAM 503 ESG Analytics · Illinois Tech Stuart Business School ·
  All monetary figures in USD unless noted · Scope 3 figures cover partial categories only
</div>
</div>

<script>
const dark = matchMedia('(prefers-color-scheme:dark)').matches;
const grid = dark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.04)';
const tick  = dark ? '#888' : '#999';
const Y  = [2020,2021,2022,2023,2024];
const s1 = [2.00,2.15,2.02,1.60,1.83];
const s2 = [7.45,8.15,9.54,10.19,10.96];
const s3 = [3.19,4.30,7.32,7.38,8.11];
const ghg= Y.map((_,i)=>+(s1[i]+s2[i]+s3[i]).toFixed(2));
const rev= [45.5,56.8,75.9,69.3,88.0];
const inten=Y.map((_,i)=>Math.round(ghg[i]*1e6/rev[i]));
const rIdx=rev.map(v=>Math.round(v/rev[0]*100));
const gIdx=ghg.map(v=>Math.round(v/ghg[0]*100));
const sc = {responsive:true,maintainAspectRatio:false,
  plugins:{legend:{display:false}},
  scales:{x:{ticks:{color:tick,font:{size:10}},grid:{color:grid}},
    y:{ticks:{color:tick,font:{size:10}},grid:{color:grid}}}};

new Chart('ghgChart',{type:'bar',
  data:{labels:Y,datasets:[
    {data:s1,backgroundColor:'#3B6D11',stack:'g',borderRadius:2},
    {data:s2,backgroundColor:'#185FA5',stack:'g',borderRadius:2},
    {data:s3,backgroundColor:'#BA7517',stack:'g',borderRadius:2}]},
  options:{...sc,scales:{x:{...sc.scales.x,stacked:true},
    y:{...sc.scales.y,stacked:true,ticks:{...sc.scales.y.ticks,callback:v=>v+'M'}}}}});

new Chart('energyChart',{type:'line',
  data:{labels:[2019,2020,2021,2022,2023,2024],datasets:[
    {data:[18890,19830,22000,22400,24700,27456],borderColor:'#185FA5',
     backgroundColor:'rgba(24,95,165,0.07)',fill:true,tension:.3,pointRadius:3,yAxisID:'y'},
    {data:[0,3,5,10.4,11.2,14.1],borderColor:'#3B6D11',borderDash:[5,3],
     tension:.3,pointRadius:3,yAxisID:'y2'}]},
  options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},
    scales:{x:{ticks:{color:tick,font:{size:10}},grid:{color:grid}},
      y:{ticks:{color:tick,font:{size:10},callback:v=>(v/1000).toFixed(0)+'k'},grid:{color:grid}},
      y2:{position:'right',ticks:{color:tick,font:{size:10},callback:v=>v+'%'},grid:{drawOnChartArea:false}}}}});

new Chart('socialChart',{type:'line',
  data:{labels:Y,datasets:[
    {data:[56.8,65.1,73.7,76.5,84.5],borderColor:'#534AB7',tension:.3,pointRadius:3,yAxisID:'y'},
    {data:[49.1,63.1,69.5,85.4,100.5],borderColor:'#BA7517',borderDash:[5,3],tension:.3,pointRadius:3,yAxisID:'y2'},
    {data:[13.0,13.3,13.3,14.1,14.6],borderColor:'#D85A30',borderDash:[3,3],tension:.3,pointRadius:3,yAxisID:'y3'}]},
  options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},
    scales:{x:{ticks:{color:tick,font:{size:10}},grid:{color:grid}},
      y:{ticks:{color:tick,font:{size:10},callback:v=>v+'k'},grid:{color:grid}},
      y2:{position:'right',ticks:{color:tick,font:{size:10},callback:v=>v+'h'},grid:{drawOnChartArea:false}},
      y3:{display:false,min:10,max:22}}}});

let _built=false;
function buildCorr(){
  if(_built) return; _built=true;
  new Chart('indexChart',{type:'line',
    data:{labels:Y,datasets:[
      {data:rIdx,borderColor:'#185FA5',tension:.3,pointRadius:5,borderWidth:2.5,label:'Revenue'},
      {data:gIdx,borderColor:'#BA7517',borderDash:[5,3],tension:.3,pointRadius:5,borderWidth:2.5,label:'GHG'}]},
    options:{...sc,plugins:{legend:{display:false}},
      scales:{x:{ticks:{color:tick,font:{size:10}},grid:{color:grid}},
        y:{ticks:{color:tick,font:{size:10}},grid:{color:grid}}}}});
  new Chart('intensityChart',{type:'bar',
    data:{labels:Y,datasets:[{data:inten,backgroundColor:Y.map((_,i)=>i===4?'#185FA5':'#85B7EB'),borderRadius:4}]},
    options:{...sc,plugins:{legend:{display:false}}}});
  new Chart('scopeRevChart',{type:'bar',
    data:{labels:Y,datasets:[
      {data:s1,backgroundColor:'#3B6D11',stack:'g',borderRadius:2},
      {data:s2,backgroundColor:'#185FA5',stack:'g',borderRadius:2},
      {data:s3,backgroundColor:'#BA7517',stack:'g',borderRadius:2},
      {data:rev,type:'line',borderColor:'#534AB7',borderWidth:2.5,tension:.3,pointRadius:4,yAxisID:'y2'}]},
    options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},
      scales:{x:{ticks:{color:tick,font:{size:10}},grid:{color:grid}},
        y:{stacked:true,ticks:{color:tick,font:{size:10},callback:v=>v+'M'},grid:{color:grid}},
        y2:{position:'right',ticks:{color:tick,font:{size:10},callback:v=>'$'+v+'B'},grid:{drawOnChartArea:false}}}}});
}

const EI=['c-e1','c-e2','c-target'], SI=['c-s'], GI=['c-g'];
const ALL=['c-e1','c-e2','c-s','c-g','c-target'];

function tab(t,btn){
  document.querySelectorAll('.pill').forEach(p=>p.classList.remove('on'));
  btn.classList.add('on');
  const corr=(t==='corr'), mat=(t==='mat'), api=(t==='api');
  document.getElementById('main-kpis').style.display=(corr||mat||api)?'none':'';
  document.getElementById('main-charts').style.display=(corr||mat||api)?'none':'';
  document.getElementById('corr-section').style.display=corr?'':'none';
  document.getElementById('mat-section').style.display=mat?'':'none';
  document.getElementById('api-section').style.display=api?'':'none';
  if(corr) buildCorr();
  if(!corr&&!mat&&!api&&t!=='all'){
    const show=t==='e'?EI:t==='s'?SI:GI;
    ALL.forEach(id=>{const el=document.getElementById(id);if(el)el.style.display=show.includes(id)?'':'none';});
  } else if(!corr&&!mat&&!api){
    ALL.forEach(id=>{const el=document.getElementById(id);if(el)el.style.display='';});
  }
}
</script>
</body>
</html>"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


# ══════════════════════════════════════════════════════════════════════
# CLI entry point
# ══════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="TSMC ESG Dashboard Flask app")
    parser.add_argument("--port", type=int, default=5000,
                        help="Port to listen on (default: 5000)")
    parser.add_argument("--host", default="127.0.0.1",
                        help="Host to bind (default: 127.0.0.1)")
    parser.add_argument("--debug", action="store_true",
                        help="Enable Flask debug mode")
    args = parser.parse_args()

    print(f"""
  TSMC ESG Dashboard — Flask App
  ─────────────────────────────────────────────────────
  Dashboard:   http://{args.host}:{args.port}/
  API docs:    http://{args.host}:{args.port}/ → API tab
  Download:    http://{args.host}:{args.port}/download/dashboard
  ─────────────────────────────────────────────────────
  JSON endpoints:
    /api/summary   /api/ghg      /api/energy
    /api/social    /api/intensity /api/correlation
    /api/targets   /api/materiality /api/disclosure
  Chart endpoints:
    /charts/ghg.png   /charts/energy.png  /charts/social.png
    /charts/correlation.png  /charts/intensity.png  /charts/targets.png
""")
    app.run(host=args.host, port=args.port, debug=args.debug)
