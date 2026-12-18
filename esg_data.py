"""
TSMC ESG Dashboard — setup.py
All shared data, color palette and matplotlib defaults.
Import this module first in every other script.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import FancyBboxPatch
from matplotlib.gridspec import GridSpec

# ── TSMC 2020-2024 actuals ─────────────────────────────────────────────
# Source: TSMC 2022, 2023, 2024 Sustainability Reports (DNV assured)

YEARS = [2020, 2021, 2022, 2023, 2024]

REVENUE    = [45.5, 56.8, 75.9, 69.3, 88.0]   # USD billions
SCOPE1     = [2.00, 2.15, 2.02, 1.60, 1.83]   # M tCO₂e
SCOPE2     = [7.45, 8.15, 9.54, 10.19, 10.96] # M tCO₂e market-based
SCOPE3     = [3.19, 4.30, 7.32, 7.38, 8.11]   # M tCO₂e (partial)
ENERGY     = [19830, 22000, 22400, 24700, 27456] # GWh
RENEW_PCT  = [3.0, 5.0, 10.4, 11.2, 14.1]     # % renewable electricity
EMPLOYEES  = [56.8, 65.1, 73.7, 76.5, 84.5]   # thousands
TRAIN_HRS  = [49.1, 63.1, 69.5, 85.4, 100.5]  # hrs / employee
WOMEN_MGMT = [13.0, 13.3, 13.3, 14.1, 14.6]  # % women in management

# 6-year energy series (2019-2024)
YEARS6     = [2019, 2020, 2021, 2022, 2023, 2024]
ENERGY6    = [18890, 19830, 22000, 22400, 24700, 27456]
RENEW6     = [0.0, 3.0, 5.0, 10.4, 11.2, 14.1]

# ── derived metrics ────────────────────────────────────────────────────
TOTAL_GHG  = [s1+s2+s3 for s1,s2,s3 in zip(SCOPE1, SCOPE2, SCOPE3)]
INTENSITY  = [round(g*1e6/(r*1000)) for g,r in zip(TOTAL_GHG, REVENUE)]   # tCO2e per USD 1M (revenue in USD bn)
REV_IDX    = [round(r/REVENUE[0]*100) for r in REVENUE]
GHG_IDX    = [round(g/TOTAL_GHG[0]*100) for g in TOTAL_GHG]

# ── color palette ──────────────────────────────────────────────────────
C = {
    'teal'   : '#0F6E56',  'teal_lt' : '#E0F2F1',  'teal_dk': '#004D40',
    'green'  : '#3B6D11',  'green_lt': '#EAF3DE',
    'blue'   : '#185FA5',  'blue_lt' : '#E6F1FB',  'blue_mid': '#85B7EB',
    'amber'  : '#BA7517',  'amber_lt': '#FAEEDA',
    'red'    : '#A32D2D',  'red_lt'  : '#FCEBEB',
    'purple' : '#534AB7',  'purple_lt': '#EEEDFE',
    'coral'  : '#D85A30',
    'gray'   : '#616161',  'gray_lt' : '#F5F5F4',
}

# ── matplotlib defaults ────────────────────────────────────────────────
plt.rcParams.update({
    'font.family'          : ['Arial', 'DejaVu Sans'],
    'font.size'            : 10,
    'axes.spines.top'      : False,
    'axes.spines.right'    : False,
    'axes.grid'            : True,
    'grid.alpha'           : 0.22,
    'grid.linewidth'       : 0.6,
    'figure.facecolor'     : 'white',
    'savefig.dpi'          : 180,
    'savefig.bbox'         : 'tight',
    'savefig.facecolor'    : 'white',
})
