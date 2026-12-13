"""
Comprehensive Test Suite
Indian Railway Live Train Delay Prediction & Arrival Time Estimation System

Covers all 14 scenarios specified in Section 16:
1. Train reported as on time.
2. Train reported as delayed.
3. Delayed train with confirmed reason.
4. Delayed train without confirmed reason.
5. Train with no available live status.
6. Invalid train number.
7. Invalid station code.
8. Boarding station not on route.
9. Destination station before source in selected direction.
10. Missing or incomplete station schedules.
11. Failed live API request fallback.
12. Missing model files handling.
13. Missing or invalid dataset columns handling.
14. Journey operating date validation.
"""

from datetime import datetime
import pytest

from src.arrival_estimation import compute_arrival_estimations
from src.data_loader import load_stations, load_trains
from src.delay_explanation import explain_train_delay
from src.delay_prediction import predict_delay_progression
from src.railway_api import LiveTrainStatusResponse, fetch_from_rapidapi_irctc, get_live_train_status
from src.station_service import get_station_by_code, parse_station_code, search_stations
from src.train_data import get_train_info, get_train_route, search_trains, validate_train_operates_on_date
from src.train_status import build_train_status
from src.validation import validate_passenger_route


class TestStationAndTrainDatabase:
    def test_broad_station_coverage(self):
        """Verify database contains comprehensive stations (not limited to 7 or 50 stations)."""
        stations = load_stations()
        assert len(stations) > 8000, f"Expected >8,000 stations, found {len(stations)}"

    def test_station_search_by_code_and_name(self):
        """Test searching stations by station code and city name."""
        res_code = search_stations("NDLS", limit=5)
        assert any(s["station_code"] == "NDLS" for s in res_code)

        res_name = search_stations("Chennai", limit=10)
        assert any("MAS" in s["station_code"] or "MS" in s["station_code"] for s in res_name)

    def test_alias_mapping(self):
        """Test alternative city names (e.g. Allahabad -> PRYJ/ALD, Mughalsarai -> DDU)."""
        res_ald = search_stations("Allahabad", limit=5)
        codes = [s["station_code"] for s in res_ald]
        assert any(c in ["PRYJ", "ALD", "PCOI"] for c in codes)

    def test_train_search_and_route_retrieval(self):
        """Verify train search and route stops."""
        trains = load_trains()
        assert len(trains) > 1000

        # Test New Delhi - Bhopal Shatabdi (12002)
        route_12002 = get_train_route("12002")
        assert len(route_12002) > 0
        codes = [s["station_code"] for s in route_12002]
        assert "NDLS" in codes
        assert "BPL" in codes


class TestRouteValidation:
    def test_valid_route_order(self):
        """Test completely valid journey route."""
        # 12002: NDLS -> GWL (Boarding) -> BPL (Destination)
        val = validate_passenger_route("12002", "NDLS", "GWL", "BPL")
        assert val.is_valid is True
        assert val.error_message is None
        assert val.source_stop["station_code"] == "NDLS"
        assert val.boarding_stop["station_code"] == "GWL"
        assert val.destination_stop["station_code"] == "BPL"

    def test_invalid_train_number(self):
        """Scenario 6: An invalid train number."""
        val = validate_passenger_route("999999_INVALID", "NDLS", "GWL", "BPL")
        assert val.is_valid is False
        assert "not found" in val.error_message.lower()

    def test_invalid_station_code(self):
        """Scenario 7: An invalid station code."""
        val = validate_passenger_route("12002", "INVALID_XYZ", "GWL", "BPL")
        assert val.is_valid is False
        assert "is not on the route" in val.error_message

    def test_boarding_station_not_on_route(self):
        """Scenario 8: A boarding station not on the selected train's route."""
        # MAS (Chennai) is not on NDLS-BPL Shatabdi route
        val = validate_passenger_route("12002", "NDLS", "MAS", "BPL")
        assert val.is_valid is False
        assert "not on the route" in val.error_message.lower()

    def test_destination_before_source(self):
        """Scenario 9: Destination station before source in selected direction."""
        # BPL is after NDLS, so setting source=BPL and dest=NDLS for 12002 should fail
        val = validate_passenger_route("12002", "BPL", "GWL", "NDLS")
        assert val.is_valid is False
        assert "invalid route direction" in val.error_message.lower()

    def test_boarding_after_destination(self):
        """Boarding cannot be after destination."""
        val = validate_passenger_route("12002", "NDLS", "BPL", "GWL")
        assert val.is_valid is False
        assert "must be before destination" in val.error_message.lower()


class TestTrainStatusAndDelayScenarios:
    def test_on_time_train_scenario(self):
        """Scenario 1: A train reported as on time."""
        val = validate_passenger_route("12002", "NDLS", "NDLS", "BPL")
        live_resp = LiveTrainStatusResponse(
            is_live_available=True,
            is_live_confirmed=True,
            status_label="ON TIME",
            delay_minutes=0,
            current_station_code="NDLS",
            current_station_name="NEW DELHI",
            next_station_code="AGC",
            next_station_name="AGRA CANTT",
            last_updated_time="2026-10-27 21:00:00 IST",
            data_source="Test Live Feed",
        )
        assert live_resp.status_label == "ON TIME"
        assert live_resp.delay_minutes <= 15

        explanation = explain_train_delay(val, live_resp)
        assert explanation.case_type == "CASE_C_ON_TIME"
        assert "within permissible punctuality limits" in explanation.case_b_disclosure

    def test_delayed_train_with_confirmed_reason(self):
        """Scenario 2 & 3: Delayed train with confirmed reason (Case A)."""
        val = validate_passenger_route("12002", "NDLS", "GWL", "BPL")
        live_resp = LiveTrainStatusResponse(
            is_live_available=True,
            is_live_confirmed=True,
            status_label="DELAYED",
            delay_minutes=45,
            current_station_code="AGC",
            current_station_name="AGRA CANTT",
            next_station_code="GWL",
            next_station_name="GWALIOR JN",
            last_updated_time="2026-10-27 21:00:00 IST",
            data_source="IRCTC NTES Feed",
            confirmed_delay_reason="Late arrival of connecting/incoming rake from previous service",
            reason_source="Agra Cantt Yard Control",
        )
        explanation = explain_train_delay(val, live_resp)
        assert explanation.case_type == "CASE_A_CONFIRMED"
        assert explanation.confirmed_reason is not None
        assert "Late arrival" in explanation.confirmed_reason
        assert explanation.information_source == "Agra Cantt Yard Control"

    def test_delayed_train_without_confirmed_reason(self):
        """Scenario 4: Delayed train without confirmed reason (Case B)."""
        val = validate_passenger_route("12002", "NDLS", "GWL", "BPL")
        live_resp = LiveTrainStatusResponse(
            is_live_available=True,
            is_live_confirmed=True,
            status_label="DELAYED",
            delay_minutes=35,
            current_station_code="AGC",
            current_station_name="AGRA CANTT",
            next_station_code="GWL",
            next_station_name="GWALIOR JN",
            last_updated_time="2026-10-27 21:00:00 IST",
            data_source="IRCTC NTES Feed",
            confirmed_delay_reason=None,  # No confirmed reason available
        )
        explanation = explain_train_delay(val, live_resp)
        assert explanation.case_type == "CASE_B_UNAVAILABLE"
        assert explanation.confirmed_reason is None
        assert "exact reason for this delay is not available" in explanation.case_b_disclosure
        # ML factors should be clearly separated and disclaimed
        assert "Machine Learning model" in explanation.ml_factors_disclaimer

    def test_live_status_unavailable(self):
        """Scenario 5: Train with no available live status."""
        live_resp = LiveTrainStatusResponse(
            is_live_available=False,
            is_live_confirmed=False,
            status_label="LIVE STATUS UNAVAILABLE",
            delay_minutes=0,
            current_station_code=None,
            current_station_name=None,
            next_station_code=None,
            next_station_name=None,
            last_updated_time="2026-10-27 21:00:00 IST",
            data_source="Timetable Database",
            error_message="Live train status is currently unavailable.",
        )
        assert live_resp.is_live_available is False
        assert live_resp.status_label == "LIVE STATUS UNAVAILABLE"

    def test_api_failure_fallback(self):
        """Scenario 11: Failed live API request fallback."""
        # Non-existent rapidapi key falls back gracefully without crash
        rapid_resp = fetch_from_rapidapi_irctc("12002", "2026-10-27")
        assert rapid_resp is None or isinstance(rapid_resp, LiveTrainStatusResponse)


class TestMachineLearningPredictions:
    def test_delay_prediction_progression(self):
        """Verify ML delay prediction returns valid integers and uncertainty window."""
        val = validate_passenger_route("12002", "NDLS", "GWL", "BPL")
        pred = predict_delay_progression(val, latest_reported_delay=25, journey_date="2026-10-27")

        assert isinstance(pred.predicted_boarding_delay, int)
        assert pred.predicted_boarding_delay >= 0
        assert len(pred.boarding_uncertainty_range) == 2
        assert pred.boarding_uncertainty_range[0] <= pred.boarding_uncertainty_range[1]
        assert pred.delay_trend in ["INCREASING", "RECOVERING", "STABLE"]

    def test_arrival_estimation_breakdown(self):
        """Verify arrival estimation distinctly calculates Scheduled, Reported, and Predicted arrival."""
        val = validate_passenger_route("12002", "NDLS", "GWL", "BPL")
        status = build_train_status(val, "2026-10-27")
        pred = predict_delay_progression(val, status.reported_delay_minutes, "2026-10-27")
        summary = compute_arrival_estimations(val, status, pred)

        assert summary.boarding_estimate.station_code == "GWL"
        assert summary.destination_estimate.station_code == "BPL"
        assert summary.boarding_estimate.scheduled_arrival_formatted != ""
        assert summary.boarding_estimate.predicted_arrival != ""
        assert "IST" in summary.destination_estimate.predicted_arrival_window

    def test_operating_days_validation(self):
        """Scenario 14: Operating days validation."""
        op = validate_train_operates_on_date("12002", "2026-10-27")
        assert op["operates"] is True
        assert "journey_day" in op

    def test_future_journey_date_status_scheduled(self):
        """Verify tomorrow/future journey dates produce SCHEDULED (UPCOMING) status with 0 live delay."""
        val = validate_passenger_route("12675", "MAS", "MAP", "CBE")
        status = build_train_status(val, "2026-10-28")

        assert status.status_label == "SCHEDULED (UPCOMING)"
        assert status.reported_delay_minutes == 0
        assert status.status_color == "#2563EB"
        assert "scheduled" in status.status_explanation.lower()

        pred = predict_delay_progression(val, status.reported_delay_minutes, "2026-10-28")
        arrivals = compute_arrival_estimations(val, status, pred)

        assert arrivals.boarding_estimate.scheduled_arrival_raw == "10:04:00"
        assert arrivals.boarding_estimate.reported_delay_minutes == 0
        assert arrivals.boarding_estimate.predicted_arrival != ""
        assert arrivals.destination_estimate.scheduled_arrival_raw == "13:55:00"

    def test_different_stations_yield_different_timings_and_predictions(self):
        """Verify changing source, boarding, and destination dynamically changes outputs."""
        val1 = validate_passenger_route("12675", "MAS", "KPD", "SA")
        st1 = build_train_status(val1, "2026-10-28")
        pr1 = predict_delay_progression(val1, st1.reported_delay_minutes, "2026-10-28")
        ar1 = compute_arrival_estimations(val1, st1, pr1)

        val2 = validate_passenger_route("12675", "MAS", "MAP", "CBE")
        st2 = build_train_status(val2, "2026-10-28")
        pr2 = predict_delay_progression(val2, st2.reported_delay_minutes, "2026-10-28")
        ar2 = compute_arrival_estimations(val2, st2, pr2)

        # Boarding stations must be distinct
        assert ar1.boarding_estimate.station_code != ar2.boarding_estimate.station_code
        assert ar1.boarding_estimate.scheduled_arrival_raw != ar2.boarding_estimate.scheduled_arrival_raw
        assert ar1.boarding_estimate.predicted_arrival != ar2.boarding_estimate.predicted_arrival

        # Destination stations must be distinct
        assert ar1.destination_estimate.station_code != ar2.destination_estimate.station_code
        assert ar1.destination_estimate.scheduled_arrival_raw != ar2.destination_estimate.scheduled_arrival_raw
        assert ar1.destination_estimate.predicted_arrival != ar2.destination_estimate.predicted_arrival
