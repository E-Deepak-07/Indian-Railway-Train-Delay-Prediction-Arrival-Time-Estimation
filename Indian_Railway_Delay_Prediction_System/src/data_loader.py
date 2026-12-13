"""
Data Loader Module
Efficiently loads, caches, and queries Indian Railway datasets and ML models.
"""

import json
import logging
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional
import joblib
import pandas as pd

from config.settings import (
    CLASSIFIER_MODEL_FILE,
    FEATURE_METADATA_FILE,
    HISTORICAL_DELAYS_FILE,
    MODEL_METRICS_FILE,
    PROCESSED_DATA_DIR,
    REGRESSOR_MODEL_FILE,
    SCHEDULES_FILE,
    STATIONS_FILE,
    TRAINS_FILE,
)

logger = logging.getLogger(__name__)

# Local in-memory caches
_CACHED_STATIONS_DF: Optional[pd.DataFrame] = None
_CACHED_TRAINS_DF: Optional[pd.DataFrame] = None
_CACHED_MODELS: Optional[Dict[str, Any]] = None

DB_PATH = PROCESSED_DATA_DIR / "railway_data.db"


def get_db_connection() -> sqlite3.Connection:
    """Create a read-only or in-memory temp store connection to SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA temp_store = 2;")
    conn.row_factory = sqlite3.Row
    return conn


def load_stations() -> pd.DataFrame:
    """Load all 8,990+ Indian Railway stations."""
    global _CACHED_STATIONS_DF
    if _CACHED_STATIONS_DF is not None:
        return _CACHED_STATIONS_DF

    if STATIONS_FILE.exists():
        df = pd.read_parquet(STATIONS_FILE)
    elif DB_PATH.exists():
        conn = get_db_connection()
        df = pd.read_sql_query("SELECT * FROM stations ORDER BY station_name", conn)
        conn.close()
    else:
        raise FileNotFoundError("Stations database not found. Please run prepare_data.py first.")

    _CACHED_STATIONS_DF = df
    return df


def load_trains() -> pd.DataFrame:
    """Load all 5,208 Indian Railway trains."""
    global _CACHED_TRAINS_DF
    if _CACHED_TRAINS_DF is not None:
        return _CACHED_TRAINS_DF

    if TRAINS_FILE.exists():
        df = pd.read_parquet(TRAINS_FILE)
    elif DB_PATH.exists():
        conn = get_db_connection()
        df = pd.read_sql_query("SELECT * FROM trains ORDER BY train_number", conn)
        conn.close()
    else:
        raise FileNotFoundError("Trains database not found. Please run prepare_data.py first.")

    _CACHED_TRAINS_DF = df
    return df


def load_schedules_for_train(train_number: str) -> List[Dict[str, Any]]:
    """Retrieve ordered stops for a specific train."""
    clean_num = str(train_number).strip()
    if DB_PATH.exists():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM schedules 
            WHERE train_number = ? 
            ORDER BY stop_sequence ASC
        """, (clean_num,))
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        if rows:
            return rows

    # Fallback to parquet
    if SCHEDULES_FILE.exists():
        df_sched = pd.read_parquet(SCHEDULES_FILE)
        matched = df_sched[df_sched["train_number"] == clean_num].sort_values("stop_sequence")
        return matched.to_dict(orient="records")

    return []


def load_historical_delays(sample_size: Optional[int] = None) -> pd.DataFrame:
    """Load authentic historical delay records for analysis."""
    if not HISTORICAL_DELAYS_FILE.exists():
        raise FileNotFoundError("Historical delay records not found.")
    df = pd.read_parquet(HISTORICAL_DELAYS_FILE)
    if sample_size and sample_size < len(df):
        return df.sample(n=sample_size, random_state=42)
    return df


def load_ml_models() -> Dict[str, Any]:
    """Load trained Classifier, Regressor, Feature Metadata, and Metrics."""
    global _CACHED_MODELS
    if _CACHED_MODELS is not None:
        return _CACHED_MODELS

    if not (CLASSIFIER_MODEL_FILE.exists() and REGRESSOR_MODEL_FILE.exists()):
        raise FileNotFoundError("Machine Learning model files missing. Run train_models.py.")

    clf = joblib.load(CLASSIFIER_MODEL_FILE)
    reg = joblib.load(REGRESSOR_MODEL_FILE)
    metadata = joblib.load(FEATURE_METADATA_FILE)

    metrics = {}
    if MODEL_METRICS_FILE.exists():
        with open(MODEL_METRICS_FILE, "r", encoding="utf-8") as f:
            metrics = json.load(f)

    _CACHED_MODELS = {
        "classifier": clf,
        "regressor": reg,
        "metadata": metadata,
        "metrics": metrics,
    }
    return _CACHED_MODELS
