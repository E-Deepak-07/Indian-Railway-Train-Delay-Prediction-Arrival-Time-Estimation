"""
Station Service Module
Provides comprehensive search, lookup, and validation across all 8,990+
verified Indian Railway stations. Supports search by code, name, and city aliases.
"""

import logging
import re
from typing import Any, Dict, List, Optional
import pandas as pd
from src.data_loader import get_db_connection, load_stations

logger = logging.getLogger(__name__)

# Common historical and colloquial city name aliases in Indian Railways
CITY_ALIASES = {
    "allahabad": ["PRYJ", "ALD", "PCOI"],
    "prayagraj": ["PRYJ", "ALD", "PCOI"],
    "mughalsarai": ["DDU"],
    "deendayal": ["DDU"],
    "pt deen dayal": ["DDU"],
    "calcutta": ["HWH", "SDAH", "KOAA", "SHM"],
    "kolkata": ["HWH", "SDAH", "KOAA", "SHM"],
    "howrah": ["HWH"],
    "sealdah": ["SDAH"],
    "bombay": ["CSMT", "BCT", "MMCT", "LTT", "BDTS", "DR"],
    "mumbai": ["CSMT", "BCT", "MMCT", "LTT", "BDTS", "DR"],
    "madras": ["MAS", "MS", "TBM"],
    "chennai": ["MAS", "MS", "TBM"],
    "bangalore": ["SBC", "YPR", "SMVB", "BNC"],
    "bengaluru": ["SBC", "YPR", "SMVB", "BNC"],
    "trivandrum": ["TVC"],
    "thiruvananthapuram": ["TVC"],
    "cochin": ["ERS", "ERN"],
    "kochi": ["ERS", "ERN"],
    "ernakulam": ["ERS", "ERN"],
    "baroda": ["BRC"],
    "vadodara": ["BRC"],
    "banaras": ["BSB", "BSBS"],
    "varanasi": ["BSB", "BSBS"],
    "kashi": ["BSB"],
    "delhi": ["NDLS", "DLI", "NZM", "ANVT", "DEC"],
    "new delhi": ["NDLS"],
    "kanpur": ["CNB"],
    "lucknow": ["LKO", "LJN"],
    "patna": ["PNBE", "PPTA", "RJPB"],
    "ahmedabad": ["ADI"],
    "pune": ["PUNE"],
    "hyderabad": ["HYB", "SC", "KCG"],
    "secunderabad": ["SC"],
    "nagpur": ["NGP"],
    "jaipur": ["JP"],
    "bhopal": ["BPL", "RKMP"],
    "habibganj": ["RKMP"],
    "guwahati": ["GHY", "KYQ"],
    "chandigarh": ["CDG"],
    "amritsar": ["ASR"],
}


def get_station_by_code(station_code: str) -> Optional[Dict[str, Any]]:
    """Look up an authentic Indian Railway station by station code."""
    if not station_code:
        return None
    code = str(station_code).strip().upper()
    df = load_stations()
    match = df[df["station_code"] == code]
    if not match.empty:
        return match.iloc[0].to_dict()
    return None


def search_stations(query: str, limit: int = 30) -> List[Dict[str, Any]]:
    """
    Search stations by station code, station name, or alternative alias.
    Matches prefix code first, then prefix name, then substring.
    """
    if not query:
        df = load_stations()
        return df.head(limit).to_dict(orient="records")

    q_clean = query.strip()
    q_upper = q_clean.upper()
    q_lower = q_clean.lower()

    df = load_stations()

    # 1. Check exact code match
    exact_code = df[df["station_code"] == q_upper]
    if not exact_code.empty:
        records = exact_code.to_dict(orient="records")
        remaining = limit - len(records)
        if remaining > 0:
            other_matches = df[(df["station_code"].str.startswith(q_upper)) & (df["station_code"] != q_upper)]
            records.extend(other_matches.head(remaining).to_dict(orient="records"))
        return records

    # 2. Check known city alias mapping
    alias_codes = CITY_ALIASES.get(q_lower, [])
    alias_records = []
    if alias_codes:
        alias_df = df[df["station_code"].isin(alias_codes)]
        alias_records = alias_df.to_dict(orient="records")

    # 3. Code starts with query
    code_prefix = df[df["station_code"].str.startswith(q_upper, na=False)]

    # 4. Name starts with query
    name_prefix = df[df["station_name"].str.upper().str.startswith(q_upper, na=False)]

    # 5. Name contains query
    name_contains = df[df["station_name"].str.upper().str.contains(q_upper, na=False, regex=False)]

    # Combine prioritized matches and deduplicate
    combined = pd.concat([pd.DataFrame(alias_records), code_prefix, name_prefix, name_contains]).drop_duplicates(subset=["station_code"])
    return combined.head(limit).to_dict(orient="records")


def format_station_label(station: Dict[str, Any]) -> str:
    """Standardized display format: 'NEW DELHI (NDLS) - Delhi [NR]'"""
    name = station.get("station_name", "")
    code = station.get("station_code", "")
    state = station.get("state", "")
    zone = station.get("zone", "")

    label = f"{name} ({code})"
    if state and state != "Unknown":
        label += f" - {state}"
    if zone and zone != "IR":
        label += f" [{zone}]"
    return label


def parse_station_code(text: str) -> Optional[str]:
    """Extract 2-5 letter station code from user input or dropdown label."""
    if not text:
        return None
    text = str(text).strip()

    # Match code inside parentheses: e.g. "NEW DELHI (NDLS) - Delhi" -> NDLS
    match = re.search(r"\(([A-Z0-9]{2,6})\)", text)
    if match:
        return match.group(1).upper()

    # Direct uppercase code input
    direct = text.split()[0].strip().upper()
    if 2 <= len(direct) <= 6 and direct.isalnum():
        return direct

    return None


def get_station_count_and_coverage() -> Dict[str, Any]:
    """Returns official station coverage statistics."""
    df = load_stations()
    return {
        "total_stations": len(df),
        "total_states": int(df["state"].nunique()),
        "total_zones": int(df["zone"].nunique()),
        "zones_list": sorted(df["zone"].dropna().unique().tolist()),
    }
