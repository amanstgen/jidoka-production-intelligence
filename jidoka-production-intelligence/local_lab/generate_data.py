"""Generate synthetic telemetry for a fictional EV battery-module press cell."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def generate_dataset(rows: int = 6000, seed: int = 42) -> pd.DataFrame:
    if rows < 100:
        raise ValueError("Use at least 100 rows to create a useful demonstration dataset")
    rng = np.random.default_rng(seed)
    timestamps = pd.date_range("2025-01-01", periods=rows, freq="15min")
    machine_ids = rng.choice(["PRESS-01", "PRESS-02", "PRESS-03"], rows, p=[0.4, 0.35, 0.25])
    machine_bias = pd.Series(machine_ids).map({"PRESS-01": 0.0, "PRESS-02": 1.5, "PRESS-03": 3.0}).to_numpy()
    age = np.linspace(0, 1, rows)

    ambient = rng.normal(27.0, 3.0, rows).clip(18, 38)
    wear = (rng.beta(2.1, 2.0, rows) * 100 + 8 * age).clip(0, 100)
    vibration = (rng.normal(2.2, 0.75, rows) + wear / 55 + machine_bias / 8).clip(0.3, 10)
    motor_temp = (rng.normal(66, 5, rows) + vibration * 1.2 + ambient * 0.12).clip(42, 105)
    spindle_load = (rng.normal(68, 11, rows) + wear * 0.10 + machine_bias).clip(20, 110)
    coolant_pressure = (rng.normal(2.7, 0.35, rows) - wear * 0.004 - machine_bias * 0.03).clip(0.7, 4.0)
    cycle_time = (rng.normal(42, 4, rows) + wear * 0.07 + vibration * 0.6).clip(25, 75)

    # The label describes a simulated near-future failure event, not a measured outcome.
    degradation = (
        0.95 * (vibration - 4.0)
        + 0.075 * (motor_temp - 76.0)
        + 0.055 * (wear - 65.0)
        + 0.10 * (spindle_load - 78.0)
        - 1.25 * (coolant_pressure - 2.0)
        + 0.035 * (cycle_time - 45.0)
    )
    probability = 1.0 / (1.0 + np.exp(-degradation))
    labels = rng.binomial(1, probability)

    frame = pd.DataFrame(
        {
            "timestamp": timestamps,
            "machine_id": machine_ids,
            "shift": np.where((timestamps.hour >= 6) & (timestamps.hour < 14), "A", np.where((timestamps.hour >= 14) & (timestamps.hour < 22), "B", "C")),
            "ambient_temp_c": ambient.round(2),
            "motor_temp_c": motor_temp.round(2),
            "vibration_mm_s": vibration.round(3),
            "spindle_load_pct": spindle_load.round(2),
            "coolant_pressure_bar": coolant_pressure.round(3),
            "tool_wear_pct": wear.round(2),
            "cycle_time_s": cycle_time.round(2),
            "failure_within_next_shift": labels.astype(int),
        }
    )
    return frame


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=6000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("data/production_events.csv"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    frame = generate_dataset(args.rows, args.seed)
    frame.to_csv(args.output, index=False)
    print(f"Wrote {len(frame):,} synthetic rows to {args.output}")
    print(f"Simulated positive-label rate: {frame['failure_within_next_shift'].mean():.1%}")


if __name__ == "__main__":
    main()
