"""Train and evaluate the local predictive-maintenance baseline."""
from pathlib import Path

import pandas as pd

from jidoka_core import train_and_evaluate

BASE = Path(__file__).resolve().parent


def main() -> None:
    data_path = BASE / "data" / "production_events.csv"
    if not data_path.exists():
        raise SystemExit("Dataset not found. Run: python generate_data.py")
    frame = pd.read_csv(data_path, parse_dates=["timestamp"])
    metrics = train_and_evaluate(
        frame,
        BASE / "artifacts" / "maintenance_model.joblib",
        BASE / "artifacts" / "model_metrics.json",
    )
    print("Hold-out test metrics (synthetic data):")
    for metric in ("accuracy", "precision", "recall", "f1", "roc_auc"):
        print(f"  {metric:>10}: {metrics[metric]:.3f}")
    print(f"Saved model and metrics under {BASE / 'artifacts'}")


if __name__ == "__main__":
    main()
