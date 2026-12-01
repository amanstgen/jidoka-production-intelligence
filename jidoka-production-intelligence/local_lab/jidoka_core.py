"""Core logic for the local synthetic Jidoka production-intelligence prototype."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

FEATURES = [
    "ambient_temp_c",
    "motor_temp_c",
    "vibration_mm_s",
    "spindle_load_pct",
    "coolant_pressure_bar",
    "tool_wear_pct",
    "cycle_time_s",
]
TARGET = "failure_within_next_shift"
REQUIRED_COLUMNS = ["timestamp", "machine_id", "shift", *FEATURES, TARGET]


def validate_dataset(frame: pd.DataFrame) -> None:
    """Raise a useful error when a dataset does not match the expected schema."""
    missing = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing)}")
    if frame.empty:
        raise ValueError("Dataset contains no rows")
    if not set(frame[TARGET].dropna().unique()).issubset({0, 1}):
        raise ValueError(f"{TARGET} must contain only binary 0/1 labels")


def build_model(random_state: int = 42) -> Pipeline:
    """Build a compact ensemble suitable for tabular sensor features."""
    return Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=240,
                    max_depth=10,
                    min_samples_leaf=3,
                    class_weight="balanced_subsample",
                    random_state=random_state,
                    n_jobs=-1,
                ),
            ),
        ]
    )


def train_and_evaluate(
    frame: pd.DataFrame,
    model_path: str | Path,
    metrics_path: str | Path,
    random_state: int = 42,
) -> dict[str, Any]:
    """Train on a stratified split, persist the model and return hold-out metrics."""
    validate_dataset(frame)
    x = frame[FEATURES].astype(float)
    y = frame[TARGET].astype(int)
    if y.nunique() != 2 or y.value_counts().min() < 2:
        raise ValueError("At least two examples of each class are required")

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.25, random_state=random_state, stratify=y
    )
    model = build_model(random_state=random_state)
    model.fit(x_train, y_train)
    predicted = model.predict(x_test)
    probabilities = model.predict_proba(x_test)[:, 1]

    metrics: dict[str, Any] = {
        "rows": int(len(frame)),
        "train_rows": int(len(x_train)),
        "test_rows": int(len(x_test)),
        "positive_rate": float(y.mean()),
        "accuracy": float(accuracy_score(y_test, predicted)),
        "precision": float(precision_score(y_test, predicted, zero_division=0)),
        "recall": float(recall_score(y_test, predicted, zero_division=0)),
        "f1": float(f1_score(y_test, predicted, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
        "confusion_matrix": confusion_matrix(y_test, predicted).tolist(),
        "classification_report": classification_report(
            y_test, predicted, output_dict=True, zero_division=0
        ),
        "features": FEATURES,
        "target": TARGET,
        "data_note": "Synthetic demonstration data; metrics are not industrial validation.",
    }
    model_path = Path(model_path)
    metrics_path = Path(metrics_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    pd.Series(
        model.named_steps["classifier"].feature_importances_, index=FEATURES
    ).sort_values(ascending=False).rename("importance").to_csv(
        metrics_path.with_name("feature_importance.csv"), header=True
    )
    import json

    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def predict_failure_risk(model: Pipeline, sensor_values: dict[str, float]) -> float:
    """Return the estimated probability for one sensor snapshot."""
    missing = sorted(set(FEATURES) - set(sensor_values))
    if missing:
        raise ValueError(f"Missing sensor values: {', '.join(missing)}")
    row = pd.DataFrame([{key: float(sensor_values[key]) for key in FEATURES}])
    probability = float(model.predict_proba(row)[0, 1])
    return float(np.clip(probability, 0.0, 1.0))


def maintenance_guidance(sensor_values: dict[str, float]) -> list[str]:
    """Explain threshold-based checks that accompany the model score."""
    advice: list[str] = []
    if sensor_values["vibration_mm_s"] >= 5.0:
        advice.append("Inspect spindle bearings and mounting fasteners: vibration is elevated.")
    if sensor_values["motor_temp_c"] >= 82.0:
        advice.append("Check motor cooling and load conditions: motor temperature is high.")
    if sensor_values["coolant_pressure_bar"] <= 1.8:
        advice.append("Inspect coolant filter, pump and flow path: pressure is low.")
    if sensor_values["tool_wear_pct"] >= 75.0:
        advice.append("Schedule a tool inspection or replacement before the next production shift.")
    if sensor_values["spindle_load_pct"] >= 88.0:
        advice.append("Review cutting parameters and workpiece conditions: spindle load is high.")
    if not advice:
        advice.append("No individual rule threshold is currently crossed; continue routine monitoring.")
    return advice
