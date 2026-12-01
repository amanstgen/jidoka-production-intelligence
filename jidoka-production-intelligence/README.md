# Jidoka Production Intelligence — Local ML Adaptation

A laptop-runnable manufacturing analytics adaptation inspired by Snowflake's **Intelligent Jidoka System for EV Manufacturing**. This repository retains the upstream Snowflake guide and adds an independent local workflow for synthetic production data, predictive maintenance, operational monitoring, and what-if analysis.

> **Project status:** local prototype using synthetic data. It is not connected to industrial equipment, and its model metrics are not evidence of real factory performance.

## What is new in this adaptation

The `local_lab/` directory adds a local-first implementation that does not require a Snowflake account:

- A reproducible synthetic dataset for an EV battery-module assembly press cell, with machine telemetry and a clearly defined `failure_within_next_shift` target.
- A scikit-learn training pipeline with a stratified hold-out test set, precision/recall/F1/ROC-AUC reporting, and feature-importance export.
- A Streamlit operations dashboard for production trends, machine-level risk review, and sensor-level what-if analysis.
- Rule-based maintenance guidance alongside the model score so an operator can see why an alert is raised.
- Small automated tests for data generation and prediction contracts.

### Baseline evaluation from the included seed-42 run

The current generated-data run produced **ROC-AUC 0.896, F1 0.701, precision 0.665 and recall 0.741** on a stratified held-out split. These are reproducible demonstration metrics for the synthetic label-generation process only; they must not be presented as real-factory performance.

![Feature importance on generated press-cell data](local_lab/assets/feature_importance.png)

The original Snowflake implementation remains available in the repository's original paths. The original project README is preserved as [`UPSTREAM_README.md`](UPSTREAM_README.md), and the upstream Apache-2.0 license is retained. The local adaptation is separately identified and does not imply affiliation with Snowflake.

## Architecture

```text
Synthetic telemetry generator
          |
          v
Production event CSV  ---> Feature/label validation
          |                         |
          v                         v
Scikit-learn training pipeline --> Model + evaluation metrics
          |                         |
          +------------+------------+
                       v
              Streamlit dashboard
              - OEE-style indicators
              - machine risk ranking
              - sensor what-if analysis
              - maintenance guidance
```

## Run locally (Windows / macOS / Linux)

Python 3.10 or newer is recommended.

```bash
cd local_lab
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install dependencies and build the reproducible dataset/model:

```bash
pip install -r requirements.txt
python generate_data.py --rows 6000 --seed 42
python train_model.py
```

Launch the dashboard:

```bash
streamlit run app.py
```

The dashboard opens in your browser. It reads the generated CSV and trained model from `local_lab/data/` and `local_lab/artifacts/`.

## Validate the pipeline

```bash
pip install pytest
pytest -q
```

## Main files

| Path | Purpose |
|---|---|
| `local_lab/generate_data.py` | Creates reproducible synthetic press-cell telemetry |
| `local_lab/jidoka_core.py` | Dataset schema, training, inference and maintenance rules |
| `local_lab/train_model.py` | Trains and evaluates the classifier |
| `local_lab/app.py` | Interactive Streamlit dashboard and what-if controls |
| `local_lab/tests/` | Unit tests for the local pipeline |
| `scripts/`, `streamlit/`, `notebooks/`, `data/` | Retained upstream Snowflake guide assets |

## Important interpretation notes

- The generated records are synthetic and intentionally encode degradation patterns. A high test score on this dataset does **not** establish real-world predictive-maintenance accuracy.
- The dashboard's availability/quality figures are operational indicators calculated from generated records; they are not validated plant KPIs.
- The what-if tool changes sensor inputs and estimates model risk. It is a scenario analysis aid, not a causal digital twin.
- Do not connect the prototype to production machinery or use its output as a safety interlock.

## Upstream attribution

This work builds on and retains the Snowflake guide:

- **Original repository:** [Snowflake-Labs/sfguide-intelligent-jidoka-system-for-ev-manufacturing](https://github.com/Snowflake-Labs/sfguide-intelligent-jidoka-system-for-ev-manufacturing)
- **Original author/maintainer:** Snowflake Labs
- **Upstream license:** Apache License 2.0 (see [`LICENSE`](LICENSE))
- **Local contribution:** the `local_lab/` Python implementation, synthetic press-cell scenario, evaluation pipeline, dashboard, tests, and this adaptation documentation.

Please preserve the upstream copyright and license notices when redistributing the retained upstream files.
