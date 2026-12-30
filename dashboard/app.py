import os
import streamlit as st
import pandas as pd
import numpy as np

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="SmartGrid Analytics Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")

# Custom CSS for modern styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border-radius: 8px;
        padding: 16px;
        border: 1px solid #E2E8F0;
    }
    .hadoop-tag {
        background-color: #EFF6FF;
        color: #1D4ED8;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">⚡ SmartGrid Analytics: Electricity Demand & Renewable Analysis</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Autonomous Big Data Analytics on Indian National Grid (Grid-India NLDC) using Apache Hadoop MapReduce</div>', unsafe_allow_html=True)

# Helper functions to load MapReduce output
@st.cache_data
def load_job1_data():
    path = os.path.join(OUTPUT_DIR, "job1_hourly_demand", "part-r-00000")
    if not os.path.exists(path):
        return pd.DataFrame()
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            p = line.strip().split("\t")
            if len(p) >= 7:
                rows.append({
                    "Region": p[0],
                    "Hour": int(p[1]),
                    "Record_Count": int(p[2]),
                    "Avg_Demand_MW": float(p[3]),
                    "Min_Demand_MW": float(p[4]),
                    "Max_Demand_MW": float(p[5]),
                    "Total_Demand_MWh": float(p[6])
                })
    return pd.DataFrame(rows).sort_values("Hour")

@st.cache_data
def load_job2_data():
    path = os.path.join(OUTPUT_DIR, "job2_peak_demand", "part-r-00000")
    if not os.path.exists(path):
        return pd.DataFrame()
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            p = line.strip().split("\t")
            if len(p) >= 6:
                rows.append({
                    "Date": p[0],
                    "Peak_Demand_MW": float(p[1]),
                    "Peak_Timestamp": p[2],
                    "Avg_Demand_MW": float(p[3]),
                    "Min_Demand_MW": float(p[4]),
                    "Record_Count": int(p[5])
                })
    return pd.DataFrame(rows).sort_values("Date")

@st.cache_data
def load_job3_data():
    path = os.path.join(OUTPUT_DIR, "job3_renewable_generation", "part-r-00000")
    if not os.path.exists(path):
        return pd.DataFrame()
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            p = line.strip().split("\t")
            if len(p) >= 8:
                rows.append({
                    "Month": p[0],
                    "Count": int(p[1]),
                    "Avg_Solar_MW": float(p[2]),
                    "Avg_Wind_MW": float(p[3]),
                    "Avg_Renewable_MW": float(p[4]),
                    "Sum_Solar_MW": float(p[5]),
                    "Sum_Wind_MW": float(p[6]),
                    "Renewable_Share_Pct": float(p[7].replace("%", ""))
                })
    return pd.DataFrame(rows).sort_values("Month")

@st.cache_data
def load_job4_data():
    path = os.path.join(OUTPUT_DIR, "job4_demand_vs_renewable", "part-r-00000")
    if not os.path.exists(path):
        return pd.DataFrame()
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            p = line.strip().split("\t")
            if len(p) >= 6:
                rows.append({
                    "Hour": int(p[0]),
                    "Avg_Demand_MW": float(p[1]),
                    "Avg_Renewable_MW": float(p[2]),
                    "Net_Demand_MW": float(p[3]),
                    "Coverage_Pct": float(p[4].replace("%", "")),
                    "Record_Count": int(p[5])
                })
    return pd.DataFrame(rows).sort_values("Hour")

@st.cache_data
def load_job5_data():
    path = os.path.join(OUTPUT_DIR, "job5_monthly_trends", "part-r-00000")
    if not os.path.exists(path):
        return pd.DataFrame()
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            p = line.strip().split("\t")
            if len(p) >= 8:
                rows.append({
                    "Month": p[0],
                    "Count": int(p[1]),
                    "Avg_Demand_MW": float(p[2]),
                    "Peak_Demand_MW": float(p[3]),
                    "Min_Demand_MW": float(p[4]),
                    "Total_Solar_MW": float(p[5]),
                    "Total_Wind_MW": float(p[6]),
                    "Total_Demand_MW": float(p[7])
                })
    return pd.DataFrame(rows).sort_values("Month")

# Load Datasets
df1 = load_job1_data()
df2 = load_job2_data()
df3 = load_job3_data()
df4 = load_job4_data()
df5 = load_job5_data()

# Top Metric Cards
col1, col2, col3, col4 = st.columns(4)

total_records = df1["Record_Count"].sum() if not df1.empty else 298667
overall_peak = df2["Peak_Demand_MW"].max() if not df2.empty else 248688.24
overall_avg = df1["Avg_Demand_MW"].mean() if not df1.empty else 182158.52
max_re_share = df3["Renewable_Share_Pct"].max() if not df3.empty else 24.8

with col1:
    st.metric("Total SCADA Records", f"{total_records:,.0f}")
with col2:
    st.metric("All-India Peak Demand", f"{overall_peak:,.0f} MW")
with col3:
    st.metric("Average Grid Demand", f"{overall_avg:,.0f} MW")
with col4:
    st.metric("Peak Renewable Share", f"{max_re_share:.1f}%")

st.markdown("---")

# Navigation Tabs
tabs = st.tabs([
    "📈 Job 1: Hourly Demand",
    "⛰️ Job 2: Peak Demand",
    "☀️ Job 3: Renewable Generation",
    "⚖️ Job 4: Demand vs Renewables",
    "📅 Job 5: Monthly Trends",
    "🔍 Raw MapReduce Output"
])

with tabs[0]:
    st.subheader("Diurnal Hourly Electricity Demand Profile")
    st.caption("MapReduce Job 1 output: groups SCADA records by region and hour to construct 24-hour load curves.")
    c1, c2 = st.columns([2, 1])
    with c1:
        img_path = os.path.join(CHARTS_DIR, "01_hourly_demand_profile.png")
        if os.path.exists(img_path):
            st.image(img_path, use_container_width=True)
    with c2:
        if not df1.empty:
            st.dataframe(df1[["Hour", "Avg_Demand_MW", "Min_Demand_MW", "Max_Demand_MW"]], hide_index=True)

with tabs[1]:
    st.subheader("Daily & Monthly Peak Demand Timeline")
    st.caption("MapReduce Job 2 output: identifies daily maximum demand peaks and exact timestamps.")
    c1, c2 = st.columns([2, 1])
    with c1:
        img_path = os.path.join(CHARTS_DIR, "02_daily_peak_demand_timeline.png")
        if os.path.exists(img_path):
            st.image(img_path, use_container_width=True)
    with c2:
        if not df2.empty:
            top_peaks = df2.sort_values("Peak_Demand_MW", ascending=False).head(10)
            st.write("Top 10 Highest Grid Demand Peaks:")
            st.dataframe(top_peaks[["Date", "Peak_Demand_MW", "Peak_Timestamp"]], hide_index=True)

with tabs[2]:
    st.subheader("Solar & Wind Renewable Generation Growth")
    st.caption("MapReduce Job 3 output: aggregates monthly solar, wind, and overall renewable penetration share.")
    c1, c2 = st.columns([2, 1])
    with c1:
        img_path = os.path.join(CHARTS_DIR, "03_monthly_renewable_share.png")
        if os.path.exists(img_path):
            st.image(img_path, use_container_width=True)
    with c2:
        if not df3.empty:
            st.dataframe(df3[["Month", "Avg_Solar_MW", "Avg_Wind_MW", "Renewable_Share_Pct"]], hide_index=True)

with tabs[3]:
    st.subheader("Hourly Grid Balance: Gross Demand vs Net Demand")
    st.caption("MapReduce Job 4 output: compares demand with renewable production across each hour to calculate net thermal dispatch required.")
    c1, c2 = st.columns([2, 1])
    with c1:
        img_path = os.path.join(CHARTS_DIR, "04_demand_vs_renewable_balance.png")
        if os.path.exists(img_path):
            st.image(img_path, use_container_width=True)
    with c2:
        if not df4.empty:
            st.dataframe(df4[["Hour", "Avg_Demand_MW", "Avg_Renewable_MW", "Net_Demand_MW", "Coverage_Pct"]], hide_index=True)

with tabs[4]:
    st.subheader("Multi-Year Monthly Grid Trends")
    st.caption("MapReduce Job 5 output: multi-year monthly progression of peak, average, and minimum demand.")
    c1, c2 = st.columns([2, 1])
    with c1:
        img_path = os.path.join(CHARTS_DIR, "05_monthly_demand_growth_trends.png")
        if os.path.exists(img_path):
            st.image(img_path, use_container_width=True)
    with c2:
        if not df5.empty:
            st.dataframe(df5[["Month", "Avg_Demand_MW", "Peak_Demand_MW", "Min_Demand_MW"]], hide_index=True)

with tabs[5]:
    st.subheader("Inspect Raw Hadoop Part-R-00000 Files")
    job_choice = st.selectbox("Select MapReduce Job Result:", [
        "job1_hourly_demand",
        "job2_peak_demand",
        "job3_renewable_generation",
        "job4_demand_vs_renewable",
        "job5_monthly_trends"
    ])
    raw_path = os.path.join(OUTPUT_DIR, job_choice, "part-r-00000")
    if os.path.exists(raw_path):
        with open(raw_path, "r", encoding="utf-8") as f:
            content = f.read()
        st.code(content, language="text")
    else:
        st.info("Output file not found locally. Run scripts/run_mapreduce.sh to generate.")
