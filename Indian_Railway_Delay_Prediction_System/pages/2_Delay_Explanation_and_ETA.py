"""
Page 2: Delay Explanation and ETA
Indian Railway Live Train Delay Prediction & Arrival Time Estimation System
"""

import sys
from datetime import datetime
from pathlib import Path
import streamlit as st

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from src.arrival_estimation import compute_arrival_estimations
from src.delay_explanation import explain_train_delay
from src.delay_prediction import predict_delay_progression
from src.train_data import get_route_stations, get_train_info
from src.train_status import build_train_status
from src.ui_helpers import apply_custom_styles, render_header, render_status_card
from src.validation import validate_passenger_route

st.set_page_config(
    page_title="Delay Explanation & ETA - Indian Railway System",
    page_icon="❓",
    layout="wide",
)

apply_custom_styles()
render_header(title="Delay Explanation & Arrival Time Estimation", subtitle="Operational Delay Root Causes • ML Contributing Factors • Journey ETAs")

# Check if session has previous status
val_res = st.session_state.get("last_validation")
status = st.session_state.get("last_status")
prediction = st.session_state.get("last_prediction")
arrivals = st.session_state.get("last_arrivals")
explanation = st.session_state.get("last_explanation")

if not val_res or not status:
    # Set default train to demonstrate
    val_res = validate_passenger_route("12002", "NDLS", "GWL", "BPL")
    today_str = datetime.today().strftime("%Y-%m-%d")
    status = build_train_status(val_res, today_str)
    prediction = predict_delay_progression(val_res, status.reported_delay_minutes, today_str)
    arrivals = compute_arrival_estimations(val_res, status, prediction)
    explanation = explain_train_delay(val_res, status.raw_status, prediction.predicted_boarding_delay)

# Train Summary Header Card
st.markdown(
    f"""
    <div class="ir-card" style="background: #F8FAFC;">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
            <div>
                <span style="font-size: 11px; font-weight: 700; color: #64748B; text-transform: uppercase;">ANALYZED SERVICE</span>
                <h3 style="margin: 2px 0 0 0; color: #0F172A;">🚆 {status.train_number} - {status.train_name}</h3>
                <p style="margin: 4px 0 0 0; font-size: 13px; color: #475569;">
                    Boarding: <b>{status.boarding_station_name} ({status.boarding_station_code})</b> ➔ 
                    Destination: <b>{arrivals.destination_estimate.station_name} ({arrivals.destination_estimate.station_code})</b>
                </p>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 11px; color: #64748B; text-transform: uppercase;">Current Live Delay</div>
                <div style="font-size: 24px; font-weight: 800; color: {'#10B981' if status.reported_delay_minutes <= 15 else '#DC2626'};">
                    {status.reported_delay_minutes} MINS
                </div>
                <div style="font-size: 11px; color: #94A3B8;">Status: {status.status_label}</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Section 8 Logic Implementation Display
st.markdown("### 🔍 Why is the train delayed today?")

if explanation.case_type == "CASE_A_CONFIRMED":
    st.markdown(
        f"""
        <div style="background: #EFF6FF; border: 1px solid #BFDBFE; border-left: 6px solid #2563EB; border-radius: 10px; padding: 18px 24px; margin-bottom: 20px;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="background: #2563EB; color: #FFFFFF; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 9999px;">CASE A</span>
                <span style="color: #1E40AF; font-size: 14px; font-weight: 700; text-transform: uppercase;">Confirmed Reported Operational Reason</span>
            </div>
            <h3 style="color: #1E3A8A; margin: 8px 0 4px 0; font-size: 20px;">{explanation.confirmed_reason}</h3>
            <p style="margin: 0; color: #475569; font-size: 13px;">
                <b>Official Information Source:</b> {explanation.information_source} &nbsp;•&nbsp; 
                <b>Bulletin Updated:</b> {explanation.last_updated_time}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
elif explanation.case_type == "CASE_B_UNAVAILABLE":
    st.markdown(
        f"""
        <div style="background: #FFFBEB; border: 1px solid #FDE68A; border-left: 6px solid #F59E0B; border-radius: 10px; padding: 18px 24px; margin-bottom: 20px;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="background: #F59E0B; color: #FFFFFF; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 9999px;">CASE B</span>
                <span style="color: #92400E; font-size: 14px; font-weight: 700; text-transform: uppercase;">Official Reason Bulletin Pending</span>
            </div>
            <h3 style="color: #78350F; margin: 8px 0 4px 0; font-size: 18px;">
                "{explanation.case_b_disclosure}"
            </h3>
            <p style="margin: 0; color: #6B7280; font-size: 13px;">
                <b>Data Source:</b> {explanation.information_source} &nbsp;•&nbsp; 
                <b>Last Checked:</b> {explanation.last_updated_time}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        f"""
        <div style="background: #ECFDF5; border: 1px solid #A7F3D0; border-left: 6px solid #10B981; border-radius: 10px; padding: 18px 24px; margin-bottom: 20px;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="background: #10B981; color: #FFFFFF; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 9999px;">ON TIME</span>
                <span style="color: #065F46; font-size: 14px; font-weight: 700; text-transform: uppercase;">Punctual Operation</span>
            </div>
            <h3 style="color: #064E3B; margin: 8px 0 4px 0; font-size: 18px;">
                Train is running within official punctuality limits (<= 15 minutes).
            </h3>
            <p style="margin: 0; color: #047857; font-size: 13px;">
                No disruption or caution bulletins logged. Data Source: {explanation.information_source}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Case C: Possible contributing factors estimated by ML
if explanation.ml_contributing_factors:
    st.markdown(
        """
        <div style="margin-top: 10px;">
            <h4 style="color: #0F172A; margin: 0 0 6px 0;">
                🤖 Machine Learning Estimated Contributing Factors
            </h4>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(f"⚠️ **Mandatory Transparency Notice:** {explanation.ml_factors_disclaimer}")

    for factor in explanation.ml_contributing_factors:
        st.markdown(
            f"""
            <div class="ir-card" style="padding: 14px 18px; margin-bottom: 12px; border-left: 4px solid #6366F1;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-size: 14px; font-weight: 700; color: #1E293B;">{factor['factor_name']}</span>
                    <span style="font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 6px; background: #EEF2FF; color: #4F46E5;">
                        Impact: {factor['impact_level']} (Hist Share: {factor['historical_delay_share']})
                    </span>
                </div>
                <p style="font-size: 13px; color: #475569; margin: 6px 0 0 0;">
                    {factor['description']}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("---")

# Arrival Time Estimation & Progression
st.markdown("### ⏱️ Estimated Arrival Times & Delay Progression")

c_prog1, c_prog2, c_prog3 = st.columns(3)

with c_prog1:
    st.markdown(
        f"""
        <div class="metric-tile">
            <div class="metric-tile-label">Current Reported Delay</div>
            <div class="metric-tile-value">{status.reported_delay_minutes} <span style="font-size: 14px;">min</span></div>
            <div class="metric-tile-sub">Latest track reporting point</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c_prog2:
    st.markdown(
        f"""
        <div class="metric-tile">
            <div class="metric-tile-label">Estimated Additional Delay</div>
            <div class="metric-tile-value" style="color: {'#DC2626' if prediction.estimated_additional_delay_at_destination > 0 else '#10B981'};">
                {'+' if prediction.estimated_additional_delay_at_destination > 0 else ''}{prediction.estimated_additional_delay_at_destination} <span style="font-size: 14px;">min</span>
            </div>
            <div class="metric-tile-sub">{prediction.delay_trend} along remaining route</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c_prog3:
    st.markdown(
        f"""
        <div class="metric-tile">
            <div class="metric-tile-label">Predicted Destination Delay</div>
            <div class="metric-tile-value" style="color: #7C3AED;">
                {prediction.predicted_destination_delay} <span style="font-size: 14px;">min</span>
            </div>
            <div class="metric-tile-sub">Uncertainty: {prediction.destination_uncertainty_range[0]} - {prediction.destination_uncertainty_range[1]} min</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.info(f"📈 **Journey Delay Outlook:** {prediction.delay_trend_description}")

# Detailed Comparison Table
st.markdown("#### 📊 Boarding vs Destination Timetable Audit")
b = arrivals.boarding_estimate
d = arrivals.destination_estimate

table_data = [
    {
        "Journey Stage": f"Boarding Station: {b.station_name} ({b.station_code})",
        "Scheduled Timetable": b.scheduled_arrival_formatted,
        "Reported Arrival": b.latest_reported_arrival,
        "Predicted Arrival": b.predicted_arrival,
        "95% Confidence Window": b.predicted_arrival_window,
        "Delay Minutes": f"{b.predicted_total_delay_minutes} min",
    },
    {
        "Journey Stage": f"Destination: {d.station_name} ({d.station_code})",
        "Scheduled Timetable": d.scheduled_arrival_formatted,
        "Reported Arrival": d.latest_reported_arrival,
        "Predicted Arrival": d.predicted_arrival,
        "95% Confidence Window": d.predicted_arrival_window,
        "Delay Minutes": f"{d.predicted_total_delay_minutes} min",
    },
]

st.dataframe(table_data, use_container_width=True)

st.caption(
    "⚠️ **Legal & Technical Disclosure:** Predictions are generated by machine learning regression models "
    "(HistGradientBoosting, MAE: 3.26 mins) trained on authentic Indian Railway operational delay records. "
    "Predictions represent probabilistic estimates and must not be treated as confirmed operational actuals."
)
