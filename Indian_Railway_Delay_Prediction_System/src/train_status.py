"""
Train Status Module
Processes and structures the train status response for display cards.
Handles ON TIME, DELAYED, EARLY, and LIVE STATUS UNAVAILABLE states.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, Optional
from src.railway_api import LiveTrainStatusResponse, get_live_train_status
from src.validation import RouteValidationResult


@dataclass
class FormattedTrainStatus:
    status_label: str  # "ON TIME", "DELAYED", "EARLY", "LIVE STATUS UNAVAILABLE"
    status_color: str  # Hex or CSS class
    status_badge_icon: str
    status_explanation: str
    train_number: str
    train_name: str
    journey_date: str
    boarding_station_name: str
    boarding_station_code: str
    scheduled_arrival: str
    scheduled_departure: str
    latest_reported_arrival: str
    reported_delay_minutes: int
    is_live_confirmed: bool
    information_source: str
    last_updated_time: str
    current_location_desc: str
    raw_status: LiveTrainStatusResponse


def build_train_status(
    validation_result: RouteValidationResult,
    journey_date: str,
) -> FormattedTrainStatus:
    """Constructs the comprehensive train status payload."""
    train_info = validation_result.train_info or {}
    t_num = str(train_info.get("train_number", "")).strip()
    t_name = str(train_info.get("train_name", "")).strip()

    boarding_stop = validation_result.boarding_stop or {}
    b_name = boarding_stop.get("station_name", "Unknown Station")
    b_code = boarding_stop.get("station_code", "")
    sched_arr = boarding_stop.get("arrival_time", "None")
    sched_dep = boarding_stop.get("departure_time", "None")

    # If boarding station is origin, arrival may be 'None'
    display_sched_arr = sched_arr if sched_arr != "None" else sched_dep

    source_stop = validation_result.source_stop or {}
    s_code = source_stop.get("station_code", "")
    dest_stop = validation_result.destination_stop or {}
    d_code = dest_stop.get("station_code", "")

    # Fetch live status response with full station and date context
    live_resp = get_live_train_status(
        train_number=t_num,
        journey_date=journey_date,
        boarding_station_code=b_code,
        source_station_code=s_code,
        destination_station_code=d_code,
    )

    delay_mins = live_resp.delay_minutes
    label = live_resp.status_label

    # Compute latest reported arrival
    latest_arr_str = display_sched_arr
    if display_sched_arr and display_sched_arr != "None":
        try:
            parts = display_sched_arr.split(":")
            clean_date = journey_date.replace("/", "-").strip()
            base_dt = datetime.strptime(f"{clean_date} {parts[0]}:{parts[1]}", "%Y-%m-%d %H:%M")
            reported_dt = base_dt + timedelta(minutes=delay_mins)
            latest_arr_str = reported_dt.strftime("%H:%M IST")
        except Exception:
            latest_arr_str = display_sched_arr

    # Status attributes & explanations tailored to operational state
    if label == "SCHEDULED (UPCOMING)":
        color = "#2563EB"  # Royal Blue
        icon = "🗓️"
        explanation = (
            f"Train {t_num} ({t_name}) is scheduled for {journey_date}. "
            f"Service departs from origin {train_info.get('from_station_name')} ({train_info.get('from_station_code')}) "
            f"at {train_info.get('departure_time')} IST. Scheduled arrival at your boarding station "
            f"{b_name} ({b_code}) is {display_sched_arr} IST. Live GPS tracking will activate once the train departs. "
            "Machine Learning historical delay forecast is displayed below."
        )
    elif label == "YET TO DEPART TODAY":
        color = "#4F46E5"  # Indigo
        icon = "⏳"
        explanation = (
            f"Train {t_num} is scheduled to depart today from {train_info.get('from_station_name')} "
            f"({train_info.get('from_station_code')}) at {train_info.get('departure_time')} IST. "
            f"The train has not started its journey yet today. Scheduled arrival at {b_name} is {display_sched_arr} IST."
        )
    elif label in ["JOURNEY COMPLETED FOR TODAY", "COMPLETED JOURNEY"]:
        color = "#475569"  # Slate Gray
        icon = "🏁"
        explanation = (
            f"Train {t_num} has already concluded its scheduled service for today at "
            f"{train_info.get('to_station_name')} ({train_info.get('to_station_code')}). Next scheduled service operates tomorrow."
        )
    elif label == "DEPARTED BOARDING STATION":
        color = "#D97706"  # Amber
        icon = "⚠️"
        explanation = (
            f"Train {t_num} has already departed from your boarding station {b_name} ({b_code}) today. "
            f"It is currently en route near {live_resp.current_station_name} ({live_resp.current_station_code})."
        )
    elif label == "AT BOARDING STATION":
        color = "#059669"  # Emerald
        icon = "🚉"
        explanation = (
            f"Train {t_num} is currently at your boarding station {b_name} ({b_code})!"
        )
    elif label == "ON TIME":
        color = "#10B981"  # Emerald Green
        icon = "🟢"
        explanation = (
            f"Train is currently running ON TIME approaching your boarding station {b_name} ({b_code}). "
            "Published timetable timings are on schedule."
        )
    elif label == "EARLY":
        color = "#0EA5E9"  # Sky Blue
        icon = "⚡"
        explanation = f"Train is running EARLY by {abs(delay_mins)} minutes ahead of the published timetable."
    elif label == "DELAYED":
        color = "#EF4444"  # Red
        icon = "🔴"
        cur_desc = f"near {live_resp.current_station_name}" if live_resp.current_station_name else "en route"
        explanation = (
            f"Train is currently running DELAYED by {delay_mins} minutes {cur_desc}. "
            f"Estimated arrival at {b_name} ({b_code}) has been revised accordingly."
        )
    else:
        color = "#6B7280"  # Gray
        icon = "⚪"
        explanation = (
            "Live train status is currently unavailable from authorized tracking feeds for this train today. "
            "Timetable scheduled timings and Machine Learning arrival estimations are displayed below."
        )

    # Location description
    if label in ["SCHEDULED (UPCOMING)", "YET TO DEPART TODAY"]:
        loc = f"Origin: {train_info.get('from_station_name')} ({train_info.get('from_station_code')})"
    elif label in ["JOURNEY COMPLETED FOR TODAY", "COMPLETED JOURNEY"]:
        loc = f"Terminated at: {train_info.get('to_station_name')} ({train_info.get('to_station_code')})"
    elif live_resp.current_station_name:
        loc = f"Near {live_resp.current_station_name} ({live_resp.current_station_code})"
        if live_resp.next_station_name:
            loc += f" ➔ Next Stop: {live_resp.next_station_name} ({live_resp.next_station_code})"
    else:
        loc = f"Origin: {train_info.get('from_station_name')} ({train_info.get('from_station_code')})"

    return FormattedTrainStatus(
        status_label=label,
        status_color=color,
        status_badge_icon=icon,
        status_explanation=explanation,
        train_number=t_num,
        train_name=t_name,
        journey_date=journey_date,
        boarding_station_name=b_name,
        boarding_station_code=b_code,
        scheduled_arrival=display_sched_arr,
        scheduled_departure=sched_dep,
        latest_reported_arrival=latest_arr_str,
        reported_delay_minutes=delay_mins,
        is_live_confirmed=live_resp.is_live_confirmed,
        information_source=live_resp.data_source,
        last_updated_time=live_resp.last_updated_time,
        current_location_desc=loc,
        raw_status=live_resp,
    )
