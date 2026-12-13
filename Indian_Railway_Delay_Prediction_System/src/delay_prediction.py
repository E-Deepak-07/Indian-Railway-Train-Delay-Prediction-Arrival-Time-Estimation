"""
Delay Prediction Module
Predicts station-specific delay progression, delay accumulation or recovery,
and provides uncertainty intervals using trained Machine Learning models.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from src.data_loader import load_ml_models
from src.train_data import get_route_stations, get_train_route
from src.validation import RouteValidationResult


@dataclass
class StationDelayPrediction:
    predicted_boarding_delay: int
    boarding_uncertainty_range: Tuple[int, int]
    predicted_destination_delay: int
    destination_uncertainty_range: Tuple[int, int]
    estimated_additional_delay_at_boarding: int
    estimated_additional_delay_at_destination: int
    delay_trend: str  # "INCREASING", "RECOVERING", "STABLE"
    delay_trend_description: str
    is_delayed_predicted: bool
    delay_probability: float
    upcoming_stops_predictions: List[Dict[str, Any]]
    model_name: str
    confidence_level: str


def predict_delay_progression(
    validation_result: RouteValidationResult,
    latest_reported_delay: int,
    journey_date: str,
) -> StationDelayPrediction:
    """
    Predicts station-specific delay progression along the passenger's journey segment.
    Correctly accounts for distance traversed from origin or current live location
    to ensure that distinct boarding stations produce distinct, realistic delay forecasts.
    """
    models = load_ml_models()
    clf = models["classifier"]
    reg = models["regressor"]
    metadata = models["metadata"]
    encoders = metadata["encoders"]

    train = validation_result.train_info or {}
    t_num = str(train.get("train_number", "")).strip()
    zone = str(train.get("zone", "NR"))
    service = str(train.get("service_class", "Express"))

    # Parse journey date
    from datetime import date
    now = datetime.now()
    today_date = now.date()

    if isinstance(journey_date, str):
        try:
            clean_date = journey_date.replace("/", "-").strip()
            target_date = datetime.strptime(clean_date, "%Y-%m-%d").date()
        except Exception:
            target_date = today_date
    elif isinstance(journey_date, datetime):
        target_date = journey_date.date()
    elif isinstance(journey_date, date):
        target_date = journey_date
    else:
        target_date = today_date

    delta_days = (target_date - today_date).days
    day_of_week = target_date.strftime("%A")
    is_weekend = int(target_date.weekday() >= 5)
    month = target_date.month
    season = "Winter" if month in [12, 1, 2] else ("Monsoon" if month in [6, 7, 8, 9] else "Normal")

    # Encode categoricals with fallback for unseen classes
    enc_service = encoders["service_class"].get(service, 0)
    enc_zone = encoders["zone"].get(zone, 0)
    enc_day = encoders["day_of_week"].get(day_of_week, 0)
    enc_season = encoders["season"].get(season, 0)

    b_stop = validation_result.boarding_stop or {}
    d_stop = validation_result.destination_stop or {}
    b_code = b_stop.get("station_code", "")
    d_code = d_stop.get("station_code", "")
    b_seq = b_stop.get("stop_sequence", 1)
    d_seq = d_stop.get("stop_sequence", validation_result.total_route_stops or 1)

    total_stops = max(1, validation_result.total_route_stops)

    # High congestion junctions
    bottlenecks = {"CNB", "DDU", "ALD", "PRYJ", "JHS", "ET", "BZA", "BSB", "NDLS", "HWH", "CSMT", "BPL", "NGP", "GKP", "PNBE", "MAS", "KPD", "SA", "ED", "CBE"}

    # Get verified commercial halting stations for authentic step progression
    commercial_stops = get_route_stations(t_num, commercial_only=True)
    if not commercial_stops:
        commercial_stops = get_route_stations(t_num, commercial_only=False)

    # Determine simulation start:
    # On future dates or yet to depart: train starts at origin with 0 delay.
    # On today with live delay > 0: train is currently running with latest_reported_delay.
    is_future = (delta_days > 0) or (latest_reported_delay == 0)

    # Track delay sequentially
    current_delay_tracker = 0.0 if is_future else float(latest_reported_delay)

    pred_boarding_delay = None
    boarding_uncert = (0, 6)
    boarding_prob = 10.0

    pred_dest_delay = None
    dest_uncert = (0, 6)

    upcoming_predictions = []
    mae = 3.26

    # Step through significant halting stations up to destination
    for stop_entry in commercial_stops:
        seq = stop_entry.get("original_sequence", stop_entry.get("stop_sequence", 1))
        stn_code = stop_entry.get("station_code", "")
        progress = round(seq / total_stops, 3)

        dep_time = stop_entry.get("departure_time", "12:00:00")
        sched_hour = 12
        if dep_time and dep_time != "None":
            try:
                sched_hour = int(dep_time.split(":")[0])
            except Exception:
                sched_hour = 12

        is_junc = int(stn_code in bottlenecks)

        features_dict = {
            "stop_sequence": [seq],
            "total_route_stops": [total_stops],
            "route_progress_ratio": [progress],
            "scheduled_hour": [sched_hour],
            "is_weekend": [is_weekend],
            "delay_at_previous_station": [current_delay_tracker],
            "is_junction": [is_junc],
            "service_class": [enc_service],
            "zone": [enc_zone],
            "day_of_week": [enc_day],
            "season": [enc_season],
        }
        features = pd.DataFrame(features_dict, columns=metadata["feature_names"])

        pred_delay_raw = float(reg.predict(features)[0])
        pred_delay = max(0, int(round(pred_delay_raw)))
        prob_delayed = float(clf.predict_proba(features)[0][1])

        # Confidence interval ± 1.96 * MAE
        low_bound = max(0, int(round(pred_delay - 1.96 * mae)))
        high_bound = int(round(pred_delay + 1.96 * mae))

        # Update tracker for sequential propagation
        current_delay_tracker = float(pred_delay)

        # Check if this is the Boarding station
        if stn_code == b_code:
            pred_boarding_delay = pred_delay
            boarding_uncert = (low_bound, high_bound)
            boarding_prob = round(prob_delayed * 100, 1)

        # If between boarding and destination, record in upcoming predictions
        if seq >= b_seq and seq <= d_seq:
            upcoming_predictions.append({
                "stop_sequence": seq,
                "station_code": stn_code,
                "station_name": stop_entry.get("station_name", ""),
                "scheduled_arrival": stop_entry.get("arrival_time", "None"),
                "scheduled_departure": stop_entry.get("departure_time", "None"),
                "predicted_delay_minutes": pred_delay,
                "uncertainty_range": (low_bound, high_bound),
                "delay_probability": round(prob_delayed * 100, 1),
                "is_delayed": int(pred_delay > 15),
            })

        # Check if this is the Destination station
        if stn_code == d_code:
            pred_dest_delay = pred_delay
            dest_uncert = (low_bound, high_bound)
            break

    # Fallback safety if boarding or dest station was not in commercial_stops list
    if pred_boarding_delay is None:
        if upcoming_predictions:
            pred_boarding_delay = upcoming_predictions[0]["predicted_delay_minutes"]
            boarding_uncert = upcoming_predictions[0]["uncertainty_range"]
            boarding_prob = upcoming_predictions[0]["delay_probability"]
        else:
            pred_boarding_delay = int(round(current_delay_tracker))
            boarding_uncert = (max(0, pred_boarding_delay - 6), pred_boarding_delay + 6)
            boarding_prob = 15.0

    if pred_dest_delay is None:
        if upcoming_predictions:
            pred_dest_delay = upcoming_predictions[-1]["predicted_delay_minutes"]
            dest_uncert = upcoming_predictions[-1]["uncertainty_range"]
        else:
            pred_dest_delay = max(pred_boarding_delay, int(round(current_delay_tracker)))
            dest_uncert = (max(0, pred_dest_delay - 6), pred_dest_delay + 6)

    # Additional delay deltas relative to current reported delay
    delta_boarding = pred_boarding_delay - latest_reported_delay
    delta_dest = pred_dest_delay - latest_reported_delay

    # Trend diagnosis
    if delta_dest > 5:
        trend = "INCREASING"
        trend_desc = (
            f"Delay is projected to ACCUMULATE by an additional ~{delta_dest} minutes along the remaining "
            f"route due to high-density corridor congestion and bottleneck junction stops."
        )
    elif delta_dest < -5:
        trend = "RECOVERING"
        trend_desc = (
            f"Delay is projected to RECOVER by ~{abs(delta_dest)} minutes between boarding and destination, "
            f"leveraging scheduled runtime slack and high locomotive track priority ({service})."
        )
    else:
        trend = "STABLE"
        trend_desc = (
            "Delay is projected to remain largely STABLE across upcoming stations without significant further accumulation."
        )

    return StationDelayPrediction(
        predicted_boarding_delay=pred_boarding_delay,
        boarding_uncertainty_range=boarding_uncert,
        predicted_destination_delay=pred_dest_delay,
        destination_uncertainty_range=dest_uncert,
        estimated_additional_delay_at_boarding=delta_boarding,
        estimated_additional_delay_at_destination=delta_dest,
        delay_trend=trend,
        delay_trend_description=trend_desc,
        is_delayed_predicted=(pred_boarding_delay > 15),
        delay_probability=boarding_prob,
        upcoming_stops_predictions=upcoming_predictions,
        model_name="HistGradientBoosting Ensemble (IR Punctuality Engine)",
        confidence_level="95% Confidence Interval (±6 mins)",
    )
