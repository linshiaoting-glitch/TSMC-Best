"""
streamlit_app.py — TSMC ESG Dashboard (Streamlit version)
SAM 503 ESG Analytics | Illinois Tech Stuart School of Business

Run locally:   streamlit run streamlit_app.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from esg_data import (YEARS, YEARS6, REVENUE, SCOPE1, SCOPE2, SCOPE3, ENERGY6, RENEW6,
                      EMPLOYEES, TRAIN_HRS, WOMEN_MGMT, TOTAL_GHG, INTENSITY)
from ghg_chart import plot_ghg_stacked
from energy_chart import plot_energy
from social_chart import plot_social
from correlation import plot_correlation_index
from intensity_chart import plot_intensity
from target_bars import plot_target_bars
from traffic_light import plot_traffic_light

st.set_page_config(page_title="TSMC ESG Dashboard", layout="wide")
st.title("TSMC ESG Dashboard | Reporting Year 2024")
st.caption("Source: TSMC 2022–2024 Sustainability Reports (DNV assured) · SAM 503 ESG Analytics, Illinois Tech")

def show(plot_fn, size=(7, 4), **kw):
    fig, ax = plt.subplots(figsize=size)
    plot_fn(ax, **kw)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# KPI row
k1, k2, k3 = st.columns(3)
k1.metric("Scope 2 emissions (2024)", f"{SCOPE2[-1]:.2f}M tCO2e",
          f"{(SCOPE2[-1]/SCOPE2[-2]-1)*100:+.0f}% vs 2023", delta_color="inverse")
k2.metric("Renewable electricity (2024)", f"{RENEW6[-1]:.1f}%", "Target 60% by 2030", delta_color="off")
k3.metric("Carbon intensity (2024)", f"{INTENSITY[-1]} tCO2e / USD 1M",
          f"{(INTENSITY[-1]/INTENSITY[0]-1)*100:+.0f}% vs 2020", delta_color="inverse")

tab_env, tab_soc, tab_tgt, tab_data = st.tabs(["Environmental", "Social", "2030 targets & disclosure", "Data"])

with tab_env:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("GHG emissions by scope, 2020–2024"); show(plot_ghg_stacked, show_title=False)
        st.subheader("Revenue vs GHG (indexed, 2020 = 100)"); show(plot_correlation_index, show_title=False)
    with c2:
        st.subheader("Energy and renewables, 2019–2024"); show(plot_energy, show_title=False)
        st.subheader("Carbon intensity (tCO2e per USD 1M revenue)"); show(plot_intensity, show_title=False)

with tab_soc:
    st.subheader("Employees, training hours, and women in management")
    show(plot_social, size=(10, 4.5), show_title=False)

with tab_tgt:
    st.subheader("Progress toward 2030 targets"); show(plot_target_bars, size=(11, 4.5), show_title=False)
    st.subheader("Disclosure quality"); show(plot_traffic_light, size=(11, 4.5))

with tab_data:
    df = pd.DataFrame({"Year": YEARS, "Revenue (USD bn)": REVENUE, "Scope 1 (M t)": SCOPE1,
                       "Scope 2 (M t)": SCOPE2, "Scope 3 partial (M t)": SCOPE3,
                       "Total GHG (M t)": [round(x, 2) for x in TOTAL_GHG],
                       "Intensity (t / USD 1M)": INTENSITY, "Employees (k)": EMPLOYEES,
                       "Training hrs / employee": TRAIN_HRS, "Women in mgmt (%)": WOMEN_MGMT})
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.download_button("Download data (CSV)", df.to_csv(index=False), "tsmc_esg_data.csv")
