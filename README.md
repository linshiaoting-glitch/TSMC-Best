# TSMC ESG Dashboard

**SAM 503 ESG Analytics and Management**  
Illinois Tech · Stuart School of Business · Spring 2026

---

A fully modular Python project that ingests real ESG data from TSMC's 2022–2024 Sustainability Reports and produces an interactive web dashboard, a publication-ready static dashboard (PNG/PDF), and a JSON REST API — all driven by the same underlying dataset.

All figures sourced directly from official TSMC publications. Third-party assured by **DNV Business Assurance Co. Ltd.** Frameworks: GHG Protocol · GRI Universal Standards 2021 · SASB · TCFD · SBTi.

---

## Table of contents

1. [Project structure](#project-structure)
2. [Quick start](#quick-start)
3. [Running the Flask web app](#running-the-flask-web-app)
4. [Running the static dashboard](#running-the-static-dashboard)
5. [Module reference](#module-reference)
6. [API reference](#api-reference)
7. [Dashboard layout](#dashboard-layout)
8. [Data sources](#data-sources)
9. [Key ESG findings](#key-esg-findings)
10. [Materiality mapping](#materiality-mapping)
11. [Challenges and recommendations](#challenges-and-recommendations)
12. [Color palette](#color-palette)
13. [Course context](#course-context)
14. [License](#license)

---

## Run the Streamlit dashboard

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

To deploy on Streamlit Community Cloud, select this repository and set the main file to `streamlit_app.py`.

## Project structure

```
tsmc_esg_project/
├── app.py               # Flask web app — HTML dashboard + JSON API + PNG chart routes
├── dashboard.py         # Static dashboard — 4x3 GridSpec figure -> PNG + PDF
├── esg_data.py             # Shared data arrays, derived metrics, color palette, rcParams
├── kpi_cards.py         # draw_kpi_row() — FancyBboxPatch metric summary cards
├── ghg_chart.py         # plot_ghg_stacked() — Scope 1/2/3 stacked bar 2020-2024
├── energy_chart.py      # plot_energy() — dual y-axis: total GWh + renewable %
├── social_chart.py      # plot_social() — triple y-axis: employees, training, women
├── correlation.py       # plot_correlation_index() — revenue vs GHG indexed 2020=100
├── intensity_chart.py   # plot_intensity() — carbon intensity bar with annotations
├── traffic_light.py     # plot_traffic_light() — green/amber/red disclosure grid
├── target_bars.py       # plot_target_bars() — horizontal 2030 target progress bars
├── requirements.txt     # Python dependencies (flask, pandas, matplotlib, openpyxl)
├── README.md            # This file
├── LICENSE              # MIT License
├── .gitignore           # Python, Flask, matplotlib, macOS, IDE ignores
└── output/              # Auto-created on first run
    ├── tsmc_esg_dashboard.png
    └── tsmc_esg_dashboard.pdf
```

---

## Quick start

**Prerequisites:** Python 3.9 or later, pip.

```bash
pip install -r requirements.txt
```

---

## Running the Flask web app

```bash
python app.py
```

Opens at **http://localhost:5000/**

```bash
python app.py --port 8080          # custom port
python app.py --host 0.0.0.0       # expose to local network
python app.py --debug              # enable Flask debug/reload mode
```

The web app serves:

- `/` — full interactive HTML dashboard with tabbed navigation  
  (Environmental · Social · Governance · GHG & Revenue · Materiality · API)
- `/api/*` — nine JSON data endpoints (see [API reference](#api-reference))
- `/charts/<name>.png` — on-demand matplotlib chart images
- `/download/dashboard` — full composite dashboard PNG as a file download

---

## Running the static dashboard

```bash
python dashboard.py
```

Saves `output/tsmc_esg_dashboard.png` and `output/tsmc_esg_dashboard.pdf`.

```bash
python dashboard.py --show             # open interactive matplotlib window after saving
python dashboard.py --outdir results   # save to a custom directory
```

### Individual chart modules

Every chart module also runs standalone and saves its own PNG:

```bash
python ghg_chart.py         # -> ghg_chart.png
python energy_chart.py      # -> energy_chart.png
python social_chart.py      # -> social_chart.png
python correlation.py       # -> correlation.png
python intensity_chart.py   # -> intensity_chart.png
python traffic_light.py     # -> traffic_light.png
python target_bars.py       # -> target_bars.png
```

---

## Module reference

| Module | Key function | Description |
|--------|-------------|-------------|
| `esg_data.py` | — | All TSMC 2020-2024 data arrays, derived metrics (TOTAL_GHG, INTENSITY, REV_IDX, GHG_IDX), color palette C{}, and matplotlib.rcParams defaults |
| `kpi_cards.py` | `draw_kpi_row(ax_list, labels, values, subtexts, colors)` | Renders a row of rounded metric summary cards using FancyBboxPatch |
| `ghg_chart.py` | `plot_ghg_stacked(ax, show_title)` | Stacked bar chart with bar-top total annotations |
| `energy_chart.py` | `plot_energy(ax, show_title)` | Filled area + dual y-axis; 2030 RE100 reference line |
| `social_chart.py` | `plot_social(ax, show_title)` | Triple y-axis with offset spine for third series |
| `correlation.py` | `plot_correlation_index(ax, show_title)` | Indexed lines with shaded decoupling gap and end-point labels |
| `intensity_chart.py` | `plot_intensity(ax, show_title)` | Bar chart with cumulative change annotation |
| `traffic_light.py` | `plot_traffic_light(ax, kpis, n_cols)` | Colored patch grid — green/amber/red disclosure quality |
| `target_bars.py` | `plot_target_bars(ax, data, show_title)` | Horizontal progress bars with note annotations |
| `dashboard.py` | `build_dashboard(outdir, show)` | 4x3 GridSpec composing all panels; CLI entry point |
| `app.py` | `app` (Flask) | Web server with HTML dashboard, JSON API, and PNG chart routes |

All chart functions accept a `show_title` boolean so they compose cleanly into the GridSpec layout without redundant titles.

---

## API reference

All endpoints served by `app.py`. No authentication required in development.

| Method | Endpoint | Returns |
|--------|----------|---------|
| GET | `/` | Full interactive HTML dashboard |
| GET | `/api/summary` | Top-line KPIs: year, revenue, GHG, renewable %, intensity, employees |
| GET | `/api/ghg` | Scope 1/2/3 emissions by year with units and methodology notes |
| GET | `/api/energy` | Total energy (GWh) and renewable % by year with RE100 targets |
| GET | `/api/social` | Employees, training hours, women in management by year |
| GET | `/api/correlation` | Revenue and GHG indexed to 2020=100, plus carbon intensity |
| GET | `/api/intensity` | Carbon intensity (tCO2e per USD 1M revenue) 2020-2024 |
| GET | `/api/targets` | Each 2030 target with current value, progress %, and on/off-track status |
| GET | `/api/materiality` | 12 material ESG issues from TDDM analysis with priority and data points |
| GET | `/api/disclosure` | 12-KPI disclosure quality traffic light with overall weighted score |
| GET | `/charts/<name>.png` | Matplotlib chart as PNG image — names: ghg, energy, social, correlation, intensity, targets |
| GET | `/download/dashboard` | Full composite dashboard PNG (file download, 180 dpi) |

### Example — fetch GHG data

```bash
curl http://localhost:5000/api/ghg
```

```json
{
  "unit": "million tCO2e",
  "scope2_method": "market-based",
  "scope3_note": "partial categories only",
  "assurance": "DNV Business Assurance Co. Ltd.",
  "data": [
    {
      "year": 2020,
      "scope1_mt": 2.0,
      "scope2_market_based_mt": 7.45,
      "scope3_partial_mt": 3.19,
      "total_mt": 12.64
    }
  ]
}
```

### Example — embed a chart in another page

```html
<img src="http://localhost:5000/charts/ghg.png" alt="TSMC GHG by scope 2020-2024">
```

---

## Dashboard layout

The static dashboard and `/download/dashboard` output is a 17x14 inch figure built with a 4-row GridSpec:

| Row | Content | Column span |
|-----|---------|------------|
| 0 | KPI summary cards — Scope 2 GHG, Renewable %, Carbon intensity | 1 each (3 total) |
| 1 | GHG stacked bar (wide) + Energy dual-axis line | 2 + 1 |
| 2 | Revenue/GHG index · Carbon intensity bar · Social metrics | 1 each |
| 3 | 2030 target and goal progress (horizontal bars) | Full width (all 3 cols) |

The web dashboard adds a Materiality tab containing the full TDDM issue grid, strategic challenges card, and recommendations card.

---

## Data sources

All figures taken directly from TSMC official publications. No estimates or third-party approximations are used unless explicitly noted in the source data.

| Dataset | Value (2024) | Source | Reporting year |
|---------|-------------|--------|----------------|
| Revenue | $88.0B USD | TSMC 2024 Annual Report (SEC Form 20-F) | 2024 |
| Employees | 84,512 FTE | TSMC 2024 Annual Report | 2024 |
| Scope 1 GHG | 143,872 tCO2e | TSMC 2024 Sustainability Report | 2024 |
| Scope 2 GHG (market-based) | 10,957,397 tCO2e | TSMC 2024 Sustainability Report | 2024 |
| Scope 2 GHG (location-based) | 9,955,368 tCO2e | TSMC 2024 Sustainability Report | 2024 |
| Scope 3 GHG (partial) | ~8.1M tCO2e | TSMC 2024 Sustainability Report | 2024 |
| Total energy consumption | 27,456 GWh | TSMC 2024 Sustainability Report | 2024 |
| Renewable electricity | 14.1% | TSMC 2024 Sustainability Report | 2024 |
| Women in management | 14.6% | TSMC 2024 Sustainability Report | 2024 |
| Board independence | 70% (7 of 10) | TSMC 2024 Proxy / Annual Report | 2024 |
| Waste recycling rate | 97% | TSMC 2024 Sustainability Report | 2024 |
| Training hours per employee | 100.5 hrs | TSMC 2024 Sustainability Report | 2024 |
| Historical series 2020-2023 | Various | TSMC 2022, 2023 Sustainability Reports | 2020-2023 |

**Third-party assurance:** DNV Business Assurance Co. Ltd. (limited assurance, annual scope)  
**Reporting frameworks:** GHG Protocol Corporate Standard · GRI Universal Standards 2021 · SASB · TCFD · SBTi 1.5 degrees C aligned

---

## Key ESG findings

### Partial decoupling confirmed
Revenue CAGR was +18% from 2020-2024 while total GHG CAGR was +13%. Carbon intensity fell 15% from 278 to 237 tCO2e per USD 1M revenue. Absolute emissions still rose +65%. Relative decoupling is real; absolute decoupling has not started.

### Critical miss — unit GHG target
TSMC's per-unit GHG reduction target (-30% vs 2020 by 2030) moved in the wrong direction in 2024 (+19%). Advanced-node fabs (3nm, 2nm) consume disproportionately more energy per wafer during ramp-up. Without accelerating renewable procurement, this target is structurally unreachable.

### Renewable electricity — the defining constraint
Energy demand grew +45% in five years while renewable share rose from ~0% to only 14.1%. TSMC is at 23.5% of its 60%-by-2030 RE100 milestone. It has signed 2.9 GW of PPAs; analysts estimate 15 GW is required. The renewable supply gap is the single largest variable in TSMC's climate trajectory.

### Scope 2 electricity dominates at 52%
Purchased electricity is 52% of total GHG (Scope 1+2+3 combined) and grew +47% since 2020. Scope 2 is simultaneously the biggest source and the most actionable lever — PPAs and RECs have direct, measurable impact on this number.

### Governance disclosure gaps — DJSI risk
Gender pay gap, CEO-to-median pay ratio, and voluntary turnover rate remain undisclosed. All three are standard expectations for DJSI World Index members and MSCI ESG AAA-rated companies. These gaps create re-assessment risk in 2025 rating cycles.

---

## Materiality mapping

Issues mapped from TSMC's TDDM (Dynamic and Double Materiality) analysis. 1,693 stakeholders surveyed. Results reported to the Board quarterly.

| Priority | Material issue | Coverage in this project |
|----------|----------------|--------------------------|
| High | Climate and energy | Primary theme — all environmental charts |
| High | Innovation management | Proxy via R&D spend ($6.36B, 7.1% of revenue) |
| High | Talent attraction and retention | Employees, training hours, women in management |
| High | Sustainable supply chain | Scope 3 Category 1 spend-based estimate |
| High | Water stewardship | Disclosed at facility level; aggregate not yet available |
| Medium | Circular resources | 97% waste recycling rate |
| Medium | Occupational safety | TRIR 0.156 per 1,000 employees |
| Medium | Inclusive workplace | Women in management; Inclusion Champion Programme |
| Medium | Air pollution control | VOC -99%; NOx -40% (narrative note) |
| Lower | Product quality | Zero recalls 2024 (narrative note) |
| Lower | Customer relations | 96% trust and satisfaction rate |
| Lower | Social impact | NT$2.44B invested; 1.39M beneficiaries |

---

## Challenges and recommendations

### Challenges

1. **Electricity decarbonization speed** — Energy demand rising +8%/year. Renewables at 14.1% versus 60% target requires adding approximately 4 GW of new PPA capacity annually through 2030. TSMC has signed 2.9 GW total to date.

2. **Scope 3 opacity** — Only partial categories disclosed. Bloomberg and CDP estimate full-chain Scope 3 at approximately 15.1M tCO2e — nearly equal to Scope 1+2 combined. The SBTi 1.5 degrees C standard requires full boundary reporting by 2026.

3. **Governance disclosure gaps** — Gender pay gap, CEO pay ratio, and full voluntary turnover data are withheld. DJSI World Index and MSCI AAA ratings both flag these as improvement-required items for the 2025 re-assessment cycle.

4. **Water risk at new fab locations** — Arizona and Kumamoto (Japan) expansions face physical climate and water availability risk. TSMC restored 5M m3 in Kumamoto in 2024 — positive but not yet systematic.

### Recommendations

1. **Publish an annual renewable PPA addition target** of at least 4 GW/year, with on-site solar maximisation across all Taiwan fabs committed by 2026. Current trajectory reaches approximately 22% renewable by 2030, not 60%.

2. **Publish a full Scope 3 inventory by 2026** covering all 15 GHG Protocol categories. Anchor the S3 narrative around Category 11 (Use of Sold Products): the 4.28 kWh saved per kWh produced metric is a powerful, differentiating disclosure.

3. **Close governance data gaps in the 2025 report.** Adjusted gender pay gap, CEO-to-median pay ratio, and voluntary turnover rate are already tracked internally. Disclosure is a policy decision, not a data collection problem.

4. **Establish a Board-approved absolute GHG ceiling** — set Scope 1+2 at 2024 levels (~11.1M tCO2e). This sends a credible SBTi 1.5 degrees C signal and structurally forces all new fab projects to source renewables from commissioning.

---

## Color palette

All chart colors defined in `esg_data.py` in the `C` dictionary. Consistent use across every module ensures visual coherence between static and web outputs.

| Key | Hex | Used for |
|-----|-----|---------|
| `teal` | `#0F6E56` | Primary brand color, teal accents |
| `teal_dk` | `#004D40` | Dark headers, masthead background |
| `teal_lt` | `#E0F2F1` | Light fills, info/insight panels |
| `green` | `#3B6D11` | Scope 1, positive trends, on-track targets |
| `green_lt` | `#EAF3DE` | Recommendation panel backgrounds |
| `blue` | `#185FA5` | Scope 2, revenue series, informational |
| `blue_mid` | `#85B7EB` | Non-highlighted bar fills |
| `amber` | `#BA7517` | Scope 3, warnings, partial disclosures |
| `amber_lt` | `#FAEEDA` | Warning/insight panel backgrounds |
| `red` | `#A32D2D` | Negative trends, off-track items |
| `red_lt` | `#FCEBEB` | Challenge panel backgrounds |
| `purple` | `#534AB7` | Supply chain, secondary data series |
| `coral` | `#D85A30` | Social metric third-series accent |
| `gray` | `#616161` | Annotations, secondary text |
| `gray_lt` | `#F5F5F4` | Card and container backgrounds |

---

## Course context

| Item | Detail |
|------|--------|
| Course | SAM 503 ESG Analytics and Management |
| Institution | Illinois Tech, Stuart School of Business |
| Term | Spring 2026 |
| Labs | Lab 1 — ESG Data Quality Assessment · Lab 2 — Carbon Footprint Calculator |
| Company analyzed | TSMC (Taiwan Semiconductor Manufacturing Co.) |
| Ticker | TSM (NYSE) · 2330 (TWSE) |
| Reporting year | 2024 |

---

## License

See [LICENSE](LICENSE) for full terms.

The chart code and Flask application are released under the MIT License for academic and educational use.

All underlying ESG data is the property of Taiwan Semiconductor Manufacturing Company (TSMC) and sourced exclusively from publicly available sustainability reports and SEC filings. This project does not claim ownership of any TSMC data. Commercial use would require independent verification against TSMC's official publications.
