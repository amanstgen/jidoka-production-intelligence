"""Streamlit dashboard for the local Jidoka adaptation."""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from jidoka_core import FEATURES, maintenance_guidance, predict_failure_risk

BASE = Path(__file__).resolve().parent
DATA_PATH = BASE / "data" / "production_events.csv"
MODEL_PATH = BASE / "artifacts" / "maintenance_model.joblib"
METRICS_PATH = BASE / "artifacts" / "model_metrics.json"

st.set_page_config(page_title="Jidoka Production Intelligence", page_icon="🏭", layout="wide")
st.title("Jidoka Production Intelligence")
st.caption("Local predictive-maintenance prototype · fictional EV battery-module press cell · synthetic data only")

if not DATA_PATH.exists() or not MODEL_PATH.exists():
    st.warning("Local data/model not found. From the local_lab directory run `python generate_data.py` followed by `python train_model.py`.")
    st.stop()

frame = pd.read_csv(DATA_PATH, parse_dates=["timestamp"])
model = joblib.load(MODEL_PATH)
metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8")) if METRICS_PATH.exists() else {}

with st.sidebar:
    st.header("Production filters")
    machine = st.selectbox("Machine", ["All machines", *sorted(frame.machine_id.unique())])
    shift = st.selectbox("Shift", ["All shifts", "A", "B", "C"])

filtered = frame.copy()
if machine != "All machines":
    filtered = filtered[filtered.machine_id == machine]
if shift != "All shifts":
    filtered = filtered[filtered.shift == shift]
if filtered.empty:
    st.info("No records match the selected filters.")
    st.stop()

positive_rate = float(filtered.failure_within_next_shift.mean())
mean_vibration = float(filtered.vibration_mm_s.mean())
mean_temp = float(filtered.motor_temp_c.mean())

k1, k2, k3, k4 = st.columns(4)
k1.metric("Telemetry records", f"{len(filtered):,}")
k2.metric("Simulated near-shift risk rate", f"{positive_rate:.1%}")
k3.metric("Mean vibration", f"{mean_vibration:.2f} mm/s")
k4.metric("Mean motor temperature", f"{mean_temp:.1f} °C")
st.caption("The risk rate and sensor values are generated for this demonstration; they are not measurements from a factory.")

left, right = st.columns([1.3, 1])
with left:
    st.subheader("Machine condition trends")
    trend = filtered.sort_values("timestamp").set_index("timestamp")[["vibration_mm_s", "motor_temp_c"]].resample("4h").mean().dropna()
    st.line_chart(trend, height=280)
with right:
    st.subheader("Machine-level risk profile")
    ranking = frame.groupby("machine_id").failure_within_next_shift.mean().sort_values(ascending=False)
    st.bar_chart(ranking, height=280)

st.subheader("What-if sensor analysis")
st.write("Adjust one machine snapshot. The classifier estimates its synthetic-label risk under the changed sensor values.")
latest = filtered.sort_values("timestamp").iloc[-1]
inputs: dict[str, float] = {}
sliders = st.columns(4)
slider_specs = [
    ("ambient_temp_c", "Ambient temperature (°C)", 15.0, 45.0, 0.5),
    ("motor_temp_c", "Motor temperature (°C)", 35.0, 110.0, 1.0),
    ("vibration_mm_s", "Vibration (mm/s)", 0.0, 12.0, 0.1),
    ("spindle_load_pct", "Spindle load (%)", 10.0, 110.0, 1.0),
    ("coolant_pressure_bar", "Coolant pressure (bar)", 0.5, 4.5, 0.05),
    ("tool_wear_pct", "Tool wear (%)", 0.0, 100.0, 1.0),
    ("cycle_time_s", "Cycle time (s)", 20.0, 90.0, 0.5),
]
for index, (key, label, minimum, maximum, step) in enumerate(slider_specs):
    with sliders[index % 4]:
        inputs[key] = st.slider(label, min_value=minimum, max_value=maximum, value=float(latest[key]), step=step, key=f"scenario_{key}")

risk = predict_failure_risk(model, inputs)
risk_col, guidance_col = st.columns([1, 2])
with risk_col:
    st.metric("Estimated failure risk", f"{risk:.1%}")
    if risk >= 0.65:
        st.error("Elevated simulated risk")
    elif risk >= 0.35:
        st.warning("Moderate simulated risk")
    else:
        st.success("Lower simulated risk")
with guidance_col:
    st.markdown("**Rule-based inspection prompts**")
    for item in maintenance_guidance(inputs):
        st.write(f"- {item}")

with st.expander("Model evaluation (held-out synthetic test split)"):
    if metrics:
        metric_cols = st.columns(5)
        for col, key in zip(metric_cols, ["accuracy", "precision", "recall", "f1", "roc_auc"]):
            col.metric(key.upper(), f"{metrics.get(key, 0):.3f}")
        st.json(metrics.get("confusion_matrix", []))
        st.caption(metrics.get("data_note", ""))
    importance_path = BASE / "artifacts" / "feature_importance.csv"
    if importance_path.exists():
        importance = pd.read_csv(importance_path, index_col=0)
        st.bar_chart(importance)

st.divider()
st.caption("Decision-support demonstration only. Validate on representative, labelled plant data before drawing operational conclusions.")
