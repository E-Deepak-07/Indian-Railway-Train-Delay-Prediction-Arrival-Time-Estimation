"""
Route and Passenger Input Validation Module
Implements strict Indian Railway route-validation rules to guarantee that
Source, Boarding, and Destination stations are on the train's route and
adhere to strict journey direction and stop sequence order.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from src.station_service import get_station_by_code
from src.train_data import get_train_info, get_train_route


@dataclass
class RouteValidationResult:
    is_valid: bool
    error_message: Optional[str]
    train_info: Optional[Dict[str, Any]] = None
    source_stop: Optional[Dict[str, Any]] = None
    boarding_stop: Optional[Dict[str, Any]] = None
    destination_stop: Optional[Dict[str, Any]] = None
    total_route_stops: int = 0
    stops_between_boarding_and_destination: int = 0
    scheduled_boarding_arrival: Optional[str] = None
    scheduled_boarding_departure: Optional[str] = None
    scheduled_destination_arrival: Optional[str] = None
    segment_stops: Optional[List[Dict[str, Any]]] = None


def validate_passenger_route(
    train_number: str,
    source_code: str,
    boarding_code: str,
    destination_code: str,
) -> RouteValidationResult:
    """
    Validates that:
    1. Train exists in verified database.
    2. Train has an authentic schedule route.
    3. Source, Boarding, and Destination exist on the train's route.
    4. Route order: Source <= Boarding < Destination.
    """
    clean_train_num = str(train_number).strip() if train_number else ""
    s_code = str(source_code).strip().upper() if source_code else ""
    b_code = str(boarding_code).strip().upper() if boarding_code else ""
    d_code = str(destination_code).strip().upper() if destination_code else ""

    if not clean_train_num:
        return RouteValidationResult(
            is_valid=False,
            error_message="Please select or enter a valid Train Number.",
        )

    train = get_train_info(clean_train_num)
    if not train:
        return RouteValidationResult(
            is_valid=False,
            error_message=f"Train number '{clean_train_num}' was not found in the verified Indian Railway database.",
        )

    route_stops = get_train_route(clean_train_num)
    if not route_stops:
        return RouteValidationResult(
            is_valid=False,
            error_message=(
                f"Verified route timetable for Train {clean_train_num} ({train.get('train_name', '')}) "
                "is currently unavailable in the database. Cannot validate stations without confirmed route data."
            ),
            train_info=train,
        )

    # Station existence checks
    if not s_code:
        return RouteValidationResult(
            is_valid=False,
            error_message="Please select a Source Station.",
            train_info=train,
        )
    if not b_code:
        return RouteValidationResult(
            is_valid=False,
            error_message="Please select a Boarding Station.",
            train_info=train,
        )
    if not d_code:
        return RouteValidationResult(
            is_valid=False,
            error_message="Please select a Destination Station.",
            train_info=train,
        )

    # Build station code lookup across the train's verified route
    route_map = {s["station_code"].upper(): s for s in route_stops}

    source_stop = route_map.get(s_code)
    boarding_stop = route_map.get(b_code)
    dest_stop = route_map.get(d_code)

    # Validate each station is on this train's route
    if not source_stop:
        stn = get_station_by_code(s_code)
        stn_name = stn["station_name"] if stn else s_code
        return RouteValidationResult(
            is_valid=False,
            error_message=(
                f"Validation Error: Source station '{stn_name} ({s_code})' is not on the route of "
                f"Train {clean_train_num} ({train.get('train_name')})."
            ),
            train_info=train,
        )

    if not boarding_stop:
        stn = get_station_by_code(b_code)
        stn_name = stn["station_name"] if stn else b_code
        return RouteValidationResult(
            is_valid=False,
            error_message=(
                f"Validation Error: Boarding station '{stn_name} ({b_code})' is not on the route of "
                f"Train {clean_train_num} ({train.get('train_name')})."
            ),
            train_info=train,
        )

    if not dest_stop:
        stn = get_station_by_code(d_code)
        stn_name = stn["station_name"] if stn else d_code
        return RouteValidationResult(
            is_valid=False,
            error_message=(
                f"Validation Error: Destination station '{stn_name} ({d_code})' is not on the route of "
                f"Train {clean_train_num} ({train.get('train_name')})."
            ),
            train_info=train,
        )

    # Sequence validation
    s_seq = source_stop["stop_sequence"]
    b_seq = boarding_stop["stop_sequence"]
    d_seq = dest_stop["stop_sequence"]

    # Rule 1: Source must occur before Destination
    if s_seq >= d_seq:
        return RouteValidationResult(
            is_valid=False,
            error_message=(
                f"Invalid Route Direction: Source station '{source_stop['station_name']} ({s_code})' "
                f"(Stop #{s_seq}) does not occur before Destination station '{dest_stop['station_name']} ({d_code})' "
                f"(Stop #{d_seq}) for Train {clean_train_num}."
            ),
            train_info=train,
            source_stop=source_stop,
            boarding_stop=boarding_stop,
            destination_stop=dest_stop,
        )

    # Rule 2: Boarding must be >= Source (can be same if boarding at source)
    if b_seq < s_seq:
        return RouteValidationResult(
            is_valid=False,
            error_message=(
                f"Invalid Boarding Station: Boarding station '{boarding_stop['station_name']} ({b_code})' "
                f"(Stop #{b_seq}) is located before the selected journey source station "
                f"'{source_stop['station_name']} ({s_code})' (Stop #{s_seq})."
            ),
            train_info=train,
            source_stop=source_stop,
            boarding_stop=boarding_stop,
            destination_stop=dest_stop,
        )

    # Rule 3: Boarding must be < Destination
    if b_seq >= d_seq:
        return RouteValidationResult(
            is_valid=False,
            error_message=(
                f"Invalid Boarding Station: Boarding station '{boarding_stop['station_name']} ({b_code})' "
                f"(Stop #{b_seq}) must be before Destination station "
                f"'{dest_stop['station_name']} ({d_code})' (Stop #{d_seq})."
            ),
            train_info=train,
            source_stop=source_stop,
            boarding_stop=boarding_stop,
            destination_stop=dest_stop,
        )

    # Extract intermediate segment stops from boarding to destination
    segment = [
        s for s in route_stops if b_seq <= s["stop_sequence"] <= d_seq
    ]

    return RouteValidationResult(
        is_valid=True,
        error_message=None,
        train_info=train,
        source_stop=source_stop,
        boarding_stop=boarding_stop,
        destination_stop=dest_stop,
        total_route_stops=len(route_stops),
        stops_between_boarding_and_destination=len(segment),
        scheduled_boarding_arrival=boarding_stop.get("arrival_time"),
        scheduled_boarding_departure=boarding_stop.get("departure_time"),
        scheduled_destination_arrival=dest_stop.get("arrival_time"),
        segment_stops=segment,
    )
