"""
Page 1: Check Train Status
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
from src.train_data import get_route_stations, get_train_info, search_trains, validate_train_operates_on_date
from src.train_status import build_train_status
from src.ui_helpers import apply_custom_styles, render_header, render_status_card
from src.validation import validate_passenger_route

st.set_page_config(
    page_title="Check Train Status - Indian Railway Delay System",
    page_icon="🚆",
    layout="wide",
)

apply_custom_styles()
render_header(title="Check Live Train Status", subtitle="Verified Indian Railway Status & Route-Validated Timings")

st.markdown("### 🔎 Train Selection & Route Details")

col_search, col_date = st.columns([3, 1])

with col_search:
    train_query = st.text_input(
        "Search Train by Number or Name",
        value=st.session_state.get("selected_train_num", "12301"),
        placeholder="Enter train number (e.g. 12301, 12951, 12002) or train name...",
        help="Access all 5,208 authentic Indian Railway trains",
    )

with col_date:
    journey_date = st.date_input("Journey Date", value=datetime.today())

train_matches = search_trains(train_query, limit=25)

if not train_matches:
    st.error(f"No Indian Railway train matching '{train_query}' found. Please verify the train number or name.")
    st.stop()

train_dict = {
    f"{t['train_number']} - {t['train_name']} ({t['from_station_code']} ➔ {t['to_station_code']}) [{t['service_class']}]": t
    for t in train_matches
}

selected_train_label = st.selectbox("Select Train from Verified Database", options=list(train_dict.keys()))
train_obj = train_dict[selected_train_label]
train_num = train_obj["train_number"]

# Check operating day
op_check = validate_train_operates_on_date(train_num, journey_date)
if op_check["operates"]:
    st.caption(f"🗓️ {op_check['message']}")
else:
    st.warning(f"⚠️ {op_check['message']}")

# Train Details Card
with st.expander("📋 View Train Timetable & Overview", expanded=False):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Train Number", train_num)
    c2.metric("Train Name", train_obj["train_name"])
    c3.metric("Service Class", train_obj["service_class"])
    c4.metric("Railway Zone", train_obj["zone"])

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Origin Station", f"{train_obj['from_station_name']} ({train_obj['from_station_code']})")
    c6.metric("Destination Station", f"{train_obj['to_station_name']} ({train_obj['to_station_code']})")
    c7.metric("Departure Time", f"{train_obj['departure_time']} IST")
    c8.metric("Arrival Time", f"{train_obj['arrival_time']} IST")

col_hdr_stn, col_wp_toggle = st.columns([3, 1])
with col_hdr_stn:
    st.markdown("#### 🚉 Select Journey Stations")
    st.caption("Commercial passenger halting stations on the verified route in scheduled journey order.")
with col_wp_toggle:
    show_all = st.checkbox("Show all waypoints", value=False, help="Include operational technical passings and signal cabins")

# Retrieve Route
route_stops = get_route_stations(train_num, commercial_only=not show_all)
if not route_stops:
    st.error(f"Schedule route stops for Train {train_num} are not available.")
    st.stop()

route_options = {s["label"]: s["station_code"] for s in route_stops}
route_labels = list(route_options.keys())

col_src, col_brd, col_dst = st.columns(3)

with col_src:
    src_idx = 0
    selected_src_label = st.selectbox("Source Station (Origin)", options=route_labels, index=src_idx, key=f"src_{train_num}_{show_all}")

with col_brd:
    brd_idx = min(1, len(route_labels) - 1)
    selected_brd_label = st.selectbox("Boarding Station", options=route_labels, index=brd_idx, key=f"brd_{train_num}_{show_all}")

with col_dst:
    dst_idx = len(route_labels) - 1
    selected_dst_label = st.selectbox("Destination Station", options=route_labels, index=dst_idx, key=f"dst_{train_num}_{show_all}")

src_code = route_options[selected_src_label]
brd_code = route_options[selected_brd_label]
dst_code = route_options[selected_dst_label]

check_button = st.button("CHECK TRAIN STATUS NOW", type="primary")

if check_button:
    st.session_state["has_checked"] = True

if check_button or st.session_state.get("has_checked", False):
    j_date_str = journey_date.strftime("%Y-%m-%d")

    val_res = validate_passenger_route(train_num, src_code, brd_code, dst_code)

    if not val_res.is_valid:
        st.error(f"❌ {val_res.error_message}")
    else:
        status = build_train_status(val_res, j_date_str)
        pred = predict_delay_progression(val_res, status.reported_delay_minutes, j_date_str)
        arrivals = compute_arrival_estimations(val_res, status, pred)
        explanation = explain_train_delay(val_res, status.raw_status, pred.predicted_boarding_delay)

        # Update session
        st.session_state["last_validation"] = val_res
        st.session_state["last_status"] = status
        st.session_state["last_prediction"] = pred
        st.session_state["last_arrivals"] = arrivals
        st.session_state["last_explanation"] = explanation

        # Status Display
        render_status_card(status)

        # Arrival Comparison Grid
        st.markdown("### ⏱️ Station Arrival Comparison & Delay Breakdown")

        b_est = arrivals.boarding_estimate
        d_est = arrivals.destination_estimate

        col_b_card, col_d_card = st.columns(2)

        with col_b_card:
            st.markdown(
                f"""
                <div class="ir-card" style="border-top: 4px solid #2563EB;">
                    <div style="font-size: 12px; font-weight: 700; color: #2563EB; text-transform: uppercase;">BOARDING STATION</div>
                    <h3 style="margin: 4px 0 12px 0; color: #0F172A;">{b_est.station_name} ({b_est.station_code})</h3>
                    <table style="width: 100%; font-size: 14px; border-collapse: collapse;">
                        <tr style="border-bottom: 1px solid #F1F5F9; padding: 6px 0;">
                            <td style="color: #64748B; padding: 6px 0;">Scheduled Timings</td>
                            <td style="text-align: right; font-weight: 600; color: #0F172A;">Arr: {b_est.scheduled_arrival_formatted} | Dep: {b_est.scheduled_departure_formatted}</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #F1F5F9;">
                            <td style="color: #64748B; padding: 6px 0;">Latest Reported Arrival</td>
                            <td style="text-align: right; font-weight: 700; color: {'#10B981' if status.reported_delay_minutes <= 15 else '#DC2626'};">{b_est.latest_reported_arrival}</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #F1F5F9;">
                            <td style="color: #64748B; padding: 6px 0;">Reported Delay</td>
                            <td style="text-align: right; font-weight: 700;">{b_est.reported_delay_minutes} minutes</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #F1F5F9;">
                            <td style="color: #64748B; padding: 6px 0;">Predicted Boarding ETA</td>
                            <td style="text-align: right; font-weight: 800; color: #2563EB; font-size: 16px;">{b_est.predicted_arrival}</td>
                        </tr>
                        <tr>
                            <td style="color: #64748B; padding: 6px 0;">Estimated Window (95% CI)</td>
                            <td style="text-align: right; font-size: 12px; color: #475569;">{b_est.predicted_arrival_window}</td>
                        </tr>
                    </table>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_d_card:
            st.markdown(
                f"""
                <div class="ir-card" style="border-top: 4px solid #7C3AED;">
                    <div style="font-size: 12px; font-weight: 700; color: #7C3AED; text-transform: uppercase;">DESTINATION STATION</div>
                    <h3 style="margin: 4px 0 12px 0; color: #0F172A;">{d_est.station_name} ({d_est.station_code})</h3>
                    <table style="width: 100%; font-size: 14px; border-collapse: collapse;">
                        <tr style="border-bottom: 1px solid #F1F5F9; padding: 6px 0;">
                            <td style="color: #64748B; padding: 6px 0;">Scheduled Arrival</td>
                            <td style="text-align: right; font-weight: 600; color: #0F172A;">{d_est.scheduled_arrival_formatted}</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #F1F5F9;">
                            <td style="color: #64748B; padding: 6px 0;">Reported Delay Propagation</td>
                            <td style="text-align: right; font-weight: 700;">{d_est.reported_delay_minutes} minutes</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #F1F5F9;">
                            <td style="color: #64748B; padding: 6px 0;">Predicted Total Delay</td>
                            <td style="text-align: right; font-weight: 700; color: {'#10B981' if d_est.predicted_total_delay_minutes <= 15 else '#DC2626'};">{d_est.predicted_total_delay_minutes} minutes</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #F1F5F9;">
                            <td style="color: #64748B; padding: 6px 0;">Predicted Destination ETA</td>
                            <td style="text-align: right; font-weight: 800; color: #7C3AED; font-size: 16px;">{d_est.predicted_arrival}</td>
                        </tr>
                        <tr>
                            <td style="color: #64748B; padding: 6px 0;">Estimated Window (95% CI)</td>
                            <td style="text-align: right; font-size: 12px; color: #475569;">{d_est.predicted_arrival_window}</td>
                        </tr>
                    </table>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="disclaimer-box">
                ℹ️ <b>Delay Propagation Summary:</b> {arrivals.journey_trend_summary}<br>
                <b>Information Source:</b> {status.information_source} • <b>Last Updated:</b> {status.last_updated_time}
            </div>
            """,
            unsafe_allow_html=True,
        )
