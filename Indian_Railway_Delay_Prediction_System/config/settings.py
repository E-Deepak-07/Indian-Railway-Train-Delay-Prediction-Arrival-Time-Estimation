"""
Application Configuration and Settings
Indian Railway Live Train Delay Prediction, Delay Explanation and Arrival Time Estimation System
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directories
CONFIG_DIR = Path(__file__).resolve().parent
PROJECT_DIR = CONFIG_DIR.parent
DATA_DIR = PROJECT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = PROJECT_DIR / "models"

# Ensure essential directories exist
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# Load environment variables
ENV_FILE = PROJECT_DIR / ".env"
if ENV_FILE.exists():
    load_dotenv(ENV_FILE)
else:
    load_dotenv()

# Railway Data Sources & File Paths
STATIONS_FILE = PROCESSED_DATA_DIR / "stations.parquet"
STATIONS_CSV = PROCESSED_DATA_DIR / "stations.csv"
TRAINS_FILE = PROCESSED_DATA_DIR / "trains.parquet"
SCHEDULES_FILE = PROCESSED_DATA_DIR / "schedules.parquet"
HISTORICAL_DELAYS_FILE = PROCESSED_DATA_DIR / "historical_delays.parquet"

# Machine Learning Artifacts
CLASSIFIER_MODEL_FILE = MODELS_DIR / "delay_classifier.joblib"
REGRESSOR_MODEL_FILE = MODELS_DIR / "delay_regressor.joblib"
FEATURE_METADATA_FILE = MODELS_DIR / "feature_metadata.joblib"
MODEL_METRICS_FILE = MODELS_DIR / "model_metrics.json"

# Operational Thresholds (Indian Railway Standards)
# Indian Railways standard punctuality benchmark: <= 15 minutes is considered 'On Time'
ON_TIME_THRESHOLD_MINUTES = 15
SEVERE_DELAY_THRESHOLD_MINUTES = 60

# API Settings
RAILWAY_API_PROVIDER = os.getenv("RAILWAY_API_PROVIDER", "offline_verified")
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")
RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST", "irctc1.p.rapidapi.com")
DATA_GOV_IN_API_KEY = os.getenv("DATA_GOV_IN_API_KEY", "")
API_REQUEST_TIMEOUT = 12  # seconds

# Known Operational Delay Reasons Category Taxonomy
KNOWN_DELAY_CATEGORIES = {
    "LATE_INCOMING_RAKE": "Late arrival of connecting/incoming rake from previous service",
    "SIGNAL_FAILURE": "Signalling or interlocking operational difficulty",
    "TRACK_MAINTENANCE": "Scheduled safety or track renewal speed restrictions (Caution Orders)",
    "CONGESTION": "Platform unavailability or route congestion at major railway junctions",
    "HEAVY_RAINFALL": "Monsoon track submergence / waterlogging in low-lying sections",
    "FOG_POOR_VISIBILITY": "Winter dense fog speed restriction (Fog Pass Device operational limit)",
    "LOCO_TROUBLE": "Locomotive mechanical or traction power issue",
    "PASSENGER_ALARM_PULLING": "Emergency chain pulling (ACP) or passenger medical attention",
    "EXTERNAL_FACTOR": "Level crossing gate open or cattle trespass",
}

# App Display Metadata
APP_TITLE = "Indian Railway Train Delay Prediction & Arrival Time Estimation System"
APP_SUBTITLE = "Live Status • Operational Delay Reason Explanation • ML Arrival Forecasting"
APP_VERSION = "2.0.0"
AUTHOR = "Indian Railway Analytics Project"
