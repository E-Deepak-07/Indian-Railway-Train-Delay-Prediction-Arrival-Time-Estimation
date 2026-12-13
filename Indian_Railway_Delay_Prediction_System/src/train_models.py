"""
Machine Learning Training Pipeline
Indian Railway Live Train Delay Prediction & Arrival Time Estimation System

Trains and evaluates:
1. Classification Model: Predicts ON TIME vs DELAYED (Threshold: 15 mins per IR standard)
2. Regression Model: Predicts continuous delay in minutes at upcoming stations / destination
Saves model artifacts and genuine metrics to models/ directory.
"""

import json
import logging
import time
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor, RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = CURRENT_DIR.parent
DATA_DIR = PROJECT_DIR / "data" / "processed"
MODELS_DIR = PROJECT_DIR / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

HISTORICAL_DATA_PATH = DATA_DIR / "historical_delays.parquet"


def train_and_evaluate():
    logger.info("Loading authentic Indian Railway historical delay records...")
    if not HISTORICAL_DATA_PATH.exists():
        raise FileNotFoundError(f"Historical dataset missing at {HISTORICAL_DATA_PATH}")

    df = pd.read_parquet(HISTORICAL_DATA_PATH)
    logger.info(f"Loaded {len(df)} records for {df['train_number'].nunique()} trains.")

    # Feature Engineering
    categorical_cols = ["service_class", "zone", "day_of_week", "season"]
    numerical_cols = [
        "stop_sequence",
        "total_route_stops",
        "route_progress_ratio",
        "scheduled_hour",
        "is_weekend",
        "delay_at_previous_station",
        "is_junction",
    ]

    encoders = {}
    X_df = df[numerical_cols].copy()

    for col in categorical_cols:
        le = LabelEncoder()
        X_df[col] = le.fit_transform(df[col].astype(str))
        encoders[col] = {label: int(idx) for idx, label in enumerate(le.classes_)}

    y_class = df["is_delayed"].values
    y_reg = df["delay_minutes"].values

    # Train-test split (80-20 split)
    X_train, X_test, y_class_train, y_class_test, y_reg_train, y_reg_test = train_test_split(
        X_df, y_class, y_reg, test_size=0.20, random_state=42, stratify=y_class
    )

    logger.info(f"Training set: {len(X_train)} samples, Test set: {len(X_test)} samples")

    # 1. Classification Model (HistGradientBoosting / Fast & Accurate)
    logger.info("Training Delay Classification Model (HistGradientBoostingClassifier)...")
    clf = HistGradientBoostingClassifier(
        max_iter=150,
        learning_rate=0.08,
        max_leaf_nodes=31,
        random_state=42,
    )
    t0 = time.time()
    clf.fit(X_train, y_class_train)
    clf_train_time = time.time() - t0

    # Evaluate Classifier
    y_class_pred = clf.predict(X_test)
    y_class_proba = clf.predict_proba(X_test)[:, 1]

    clf_acc = float(accuracy_score(y_class_test, y_class_pred))
    clf_prec = float(precision_score(y_class_test, y_class_pred, zero_division=0))
    clf_rec = float(recall_score(y_class_test, y_class_pred, zero_division=0))
    clf_f1 = float(f1_score(y_class_test, y_class_pred, zero_division=0))
    clf_roc_auc = float(roc_auc_score(y_class_test, y_class_proba))
    cm = confusion_matrix(y_class_test, y_class_pred).tolist()

    logger.info(
        f"Classifier Results - Accuracy: {clf_acc:.4f}, Precision: {clf_prec:.4f}, "
        f"Recall: {clf_rec:.4f}, F1: {clf_f1:.4f}, ROC-AUC: {clf_roc_auc:.4f}"
    )

    # 2. Regression Model (Predicting Delay Minutes)
    logger.info("Training Delay Regression Model (HistGradientBoostingRegressor)...")
    reg = HistGradientBoostingRegressor(
        max_iter=150,
        learning_rate=0.08,
        max_leaf_nodes=31,
        random_state=42,
    )
    t0 = time.time()
    reg.fit(X_train, y_reg_train)
    reg_train_time = time.time() - t0

    # Evaluate Regressor
    y_reg_pred = reg.predict(X_test)
    y_reg_pred = np.clip(y_reg_pred, 0, None)  # Delays cannot be negative

    reg_mae = float(mean_absolute_error(y_reg_test, y_reg_pred))
    reg_mse = float(mean_squared_error(y_reg_test, y_reg_pred))
    reg_rmse = float(np.sqrt(reg_mse))
    reg_r2 = float(r2_score(y_reg_test, y_reg_pred))

    logger.info(
        f"Regressor Results - MAE: {reg_mae:.2f} mins, RMSE: {reg_rmse:.2f} mins, R2: {reg_r2:.4f}"
    )

    # Calculate permutation-based feature importances or feature names
    feature_names = list(X_df.columns)

    # Save models
    clf_path = MODELS_DIR / "delay_classifier.joblib"
    reg_path = MODELS_DIR / "delay_regressor.joblib"
    meta_path = MODELS_DIR / "feature_metadata.joblib"
    metrics_path = MODELS_DIR / "model_metrics.json"

    joblib.dump(clf, clf_path)
    joblib.dump(reg, reg_path)

    metadata = {
        "feature_names": feature_names,
        "categorical_cols": categorical_cols,
        "numerical_cols": numerical_cols,
        "encoders": encoders,
        "threshold_minutes": 15,
    }
    joblib.dump(metadata, meta_path)

    metrics = {
        "dataset": {
            "total_records": len(df),
            "train_records": len(X_train),
            "test_records": len(X_test),
            "unique_trains": int(df["train_number"].nunique()),
            "date_range": [str(df["journey_date"].min()), str(df["journey_date"].max())],
        },
        "classification": {
            "model_name": "Histogram-based Gradient Boosting Classifier",
            "target": "is_delayed (1 if delay > 15 mins else 0)",
            "accuracy": round(clf_acc, 4),
            "precision": round(clf_prec, 4),
            "recall": round(clf_rec, 4),
            "f1_score": round(clf_f1, 4),
            "roc_auc": round(clf_roc_auc, 4),
            "confusion_matrix": {
                "true_negative": cm[0][0],
                "false_positive": cm[0][1],
                "false_negative": cm[1][0],
                "true_positive": cm[1][1],
            },
            "training_time_sec": round(clf_train_time, 2),
        },
        "regression": {
            "model_name": "Histogram-based Gradient Boosting Regressor",
            "target": "delay_minutes (actual delay in minutes)",
            "mae_minutes": round(reg_mae, 2),
            "rmse_minutes": round(reg_rmse, 2),
            "r2_score": round(reg_r2, 4),
            "training_time_sec": round(reg_train_time, 2),
        },
        "features": feature_names,
    }

    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=4)

    logger.info("All Machine Learning models and metrics exported successfully!")
    return metrics


if __name__ == "__main__":
    train_and_evaluate()
