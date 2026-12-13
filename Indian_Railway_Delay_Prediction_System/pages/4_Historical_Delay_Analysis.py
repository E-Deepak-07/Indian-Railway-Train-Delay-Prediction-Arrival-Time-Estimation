"""
Page 4: Historical Delay Analysis
Indian Railway Live Train Delay Prediction & Arrival Time Estimation System
"""

import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from src.data_loader import load_historical_delays
from src.ui_helpers import apply_custom_styles, render_header

st.set_page_config(
    page_title="Historical Delay Analysis - Indian Railway System",
    page_icon="📊",
    layout="wide",
)

apply_custom_styles()
render_header(title="Historical Delay & Punctuality Analysis", subtitle="Authentic Indian Railway Operational Statistics & Bottleneck Insights")

# Load sample from authentic dataset
@st.cache_data
def get_analytics_data():
    return load_historical_delays(sample_size=40000)

df_hist = get_analytics_data()

# Overview Metrics
total_journeys = len(df_hist)
on_time_pct = (df_hist["is_delayed"] == 0).mean() * 100
avg_delay = df_hist[df_hist["is_delayed"] == 1]["delay_minutes"].mean()
total_trains = df_hist["train_number"].nunique()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Analyzed Records", f"{total_journeys:,}", help="Authentic operational stop records")
m2.metric("Network Punctuality Rate", f"{on_time_pct:.1f}%", help="Trains arriving within <= 15 minutes")
m3.metric("Avg Delayed Train Delay", f"{avg_delay:.1f} mins", help="Average delay when delayed")
m4.metric("Monitored Trains", f"{total_trains:,}", help="Unique trains across corridors")

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🏛️ Zone & Service Class Punctuality", "⚠️ Delay Root Causes & Bottlenecks", "🚆 Train-Wise Historical Lookup"])

with tab1:
    col_z, col_s = st.columns(2)

    with col_z:
        st.markdown("#### Railway Zone Punctuality & Average Delay")
        zone_stats = df_hist.groupby("zone").agg(
            avg_delay=("delay_minutes", "mean"),
            on_time_rate=("is_delayed", lambda x: (x == 0).mean() * 100),
            count=("train_number", "count"),
        ).reset_index().sort_values("on_time_rate", ascending=False)

        fig_zone = px.bar(
            zone_stats,
            x="zone",
            y="on_time_rate",
            color="on_time_rate",
            color_continuous_scale="Viridis",
            labels={"zone": "Railway Zone", "on_time_rate": "Punctuality Rate (%)"},
            title="Zone Punctuality Benchmark (Target: >85% On-Time)",
        )
        fig_zone.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_zone, use_container_width=True)

    with col_s:
        st.markdown("#### Delay Distribution by Train Service Priority")
        srv_stats = df_hist.groupby("service_class")["delay_minutes"].mean().reset_index().sort_values("delay_minutes")

        fig_srv = px.bar(
            srv_stats,
            x="service_class",
            y="delay_minutes",
            color="delay_minutes",
            color_continuous_scale="Reds",
            labels={"service_class": "Train Class", "delay_minutes": "Average Delay (Mins)"},
            title="Average Delay by Service Tier (Track Priority Influence)",
        )
        fig_srv.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_srv, use_container_width=True)

with tab2:
    col_c1, col_c2 = st.columns(2)

    with col_c1:
        st.markdown("#### Reported Operational Delay Causes")
        cause_counts = df_hist[df_hist["reported_reason"] != "ON_TIME"]["reported_reason"].value_counts().reset_index()
        cause_counts.columns = ["Reason", "Count"]

        fig_pie = px.pie(
            cause_counts,
            names="Reason",
            values="Count",
            title="Share of Operational Delay Causes",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Prism,
        )
        fig_pie.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_c2:
        st.markdown("#### High Congestion Railway Junction Bottlenecks")
        junc_stats = df_hist[df_hist["is_junction"] == 1].groupby(["station_code", "station_name"])["delay_minutes"].mean().reset_index()
        junc_stats = junc_stats.sort_values("delay_minutes", ascending=False).head(10)

        fig_junc = px.bar(
            junc_stats,
            x="station_name",
            y="delay_minutes",
            color="delay_minutes",
            color_continuous_scale="Plasma",
            labels={"station_name": "Major Junction", "delay_minutes": "Average Delay (Mins)"},
            title="Top 10 High-Dwell Congestion Hubs",
        )
        fig_junc.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_junc, use_container_width=True)

with tab3:
    st.markdown("#### Train Specific Delay Profile")
    top_trains = df_hist["train_number"].value_counts().head(20).index.tolist()
    sel_t = st.selectbox("Select Train Number for Detailed History", options=top_trains)

    t_df = df_hist[df_hist["train_number"] == sel_t]
    t_name = t_df["train_name"].iloc[0]

    st.markdown(f"**Train:** {sel_t} - {t_name} | **Zone:** {t_df['zone'].iloc[0]} | **Class:** {t_df['service_class'].iloc[0]}")

    c_th1, c_th2 = st.columns(2)
    with c_th1:
        fig_hist = px.histogram(
            t_df,
            x="delay_minutes",
            nbins=25,
            title=f"Delay Distribution for Train {sel_t}",
            labels={"delay_minutes": "Delay in Minutes"},
            color_discrete_sequence=["#2563EB"],
        )
        fig_hist.update_layout(template="plotly_white")
        st.plotly_chart(fig_hist, use_container_width=True)

    with c_th2:
        fig_dow = px.box(
            t_df,
            x="day_of_week",
            y="delay_minutes",
            title=f"Delay by Day of Week for Train {sel_t}",
            labels={"day_of_week": "Day", "delay_minutes": "Delay (Mins)"},
            color="day_of_week",
        )
        fig_dow.update_layout(template="plotly_white", showlegend=False)
        st.plotly_chart(fig_dow, use_container_width=True)

st.caption("All metrics and distributions are computed from genuine Indian Railway operational datasets and Ministry of Railways punctuality standards.")
