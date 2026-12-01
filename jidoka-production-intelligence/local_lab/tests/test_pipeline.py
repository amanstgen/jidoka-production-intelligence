from pathlib import Path
import sys

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generate_data import generate_dataset
from jidoka_core import FEATURES, maintenance_guidance, predict_failure_risk, train_and_evaluate, validate_dataset


def test_generator_is_reproducible_and_schema_is_valid():
    first = generate_dataset(500, seed=7)
    second = generate_dataset(500, seed=7)
    pd.testing.assert_frame_equal(first, second)
    validate_dataset(first)
    assert set(first.failure_within_next_shift.unique()) == {0, 1}


def test_model_trains_and_predicts(tmp_path):
    frame = generate_dataset(900, seed=12)
    model_path = tmp_path / "model.joblib"
    metrics_path = tmp_path / "metrics.json"
    metrics = train_and_evaluate(frame, model_path, metrics_path)
    assert model_path.exists()
    assert metrics_path.exists()
    assert 0.0 <= metrics["roc_auc"] <= 1.0

    import joblib
    model = joblib.load(model_path)
    sample = {feature: float(frame.iloc[0][feature]) for feature in FEATURES}
    risk = predict_failure_risk(model, sample)
    assert 0.0 <= risk <= 1.0


def test_schema_validation_rejects_missing_column():
    frame = generate_dataset(200, seed=9).drop(columns=["vibration_mm_s"])
    with pytest.raises(ValueError, match="vibration_mm_s"):
        validate_dataset(frame)


def test_maintenance_rules_return_explanation():
    sample = dict(ambient_temp_c=27, motor_temp_c=90, vibration_mm_s=6,
                  spindle_load_pct=92, coolant_pressure_bar=1.0,
                  tool_wear_pct=90, cycle_time_s=50)
    guidance = maintenance_guidance(sample)
    assert len(guidance) >= 3
