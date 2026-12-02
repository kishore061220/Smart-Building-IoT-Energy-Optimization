# Dataset of IoT-Based Energy and Environmental Parameters: A Smart Building Infrastructure 2.0

### Subtopic: Data Analysis and Predictive Modeling for Smart Building Energy Optimization

An MCA research-level mini project that analyzes IoT sensor data from a smart building (energy, temperature,
humidity, CO2, occupancy, lighting, etc.), performs statistical and exploratory analysis, detects anomalies, and
builds/evaluates machine-learning models to predict energy consumption — with explainable AI and an automatically
generated research report.

---

## Overview

This project implements a complete, runnable data-science pipeline in Python. It automatically detects relevant
columns in your dataset (even if column names differ from what is expected), cleans the data responsibly, explores
it visually and statistically, engineers leakage-free time-based features, trains multiple regression models,
evaluates them objectively, explains their predictions, and writes a Markdown research report — all with real
computed numbers, never fabricated results.

## Research Problem

Facility managers often lack a systematic, quantitative understanding of how environmental/operational IoT
readings (temperature, humidity, CO2, occupancy, lighting) relate to a building's energy consumption, and which
periods or events represent abnormal usage. This project investigates that relationship using data analytics and
machine learning.

## Objectives

1. Automatically load and validate an IoT smart-building dataset.
2. Assess data quality and handle missing values/outliers responsibly.
3. Perform exploratory and statistical analysis of energy vs environmental parameters.
4. Perform time-based analysis of consumption patterns.
5. Detect anomalous consumption events (Isolation Forest).
6. Engineer leakage-free predictive features.
7. Train and compare multiple regression models (Linear Regression, Random Forest, Gradient Boosting, XGBoost).
8. Evaluate models with MAE / RMSE / R² / MAPE and select the best one dynamically.
9. Explain model predictions with feature importance and SHAP (where available).
10. Auto-generate a complete research report answering explicit research questions.

## Dataset

The project expects an IoT smart-building dataset with columns similar to (exact names may vary — see "Robust
Column Detection" below):

- Timestamp / date / time
- Energy consumption / power / electricity usage
- Temperature, Humidity, CO2, Occupancy, Light intensity, HVAC status
- Optional: Room / Zone identifier

**If `data/raw/` is empty**, `main.py` automatically generates a clearly-labelled **synthetic demonstration
dataset** so you can see the whole pipeline run immediately. Replace it with your real dataset at any time.

### Robust Column Detection

Because real-world datasets rarely use identical column names, `src/utils.py::detect_columns()` searches every
column name for keywords such as `energy`, `power`, `electricity`, `kwh`, `temperature`, `humidity`, `co2`,
`occupancy`, `light`, `timestamp`, `date`, etc. (see `config/config.py::COLUMN_KEYWORDS`). This means columns like
`Energy Consumption (kWh)`, `Power_Consumption`, or `electricity_usage` are all recognized automatically. If a key
column (e.g. energy) cannot be found, the program clearly reports what was found and what is missing instead of
crashing.

## Features

- Automatic multi-format dataset loading (`.csv`, `.xlsx`, `.xls`) with automatic best-dataset selection if
  multiple files exist.
- Data-quality report (missing values, duplicates, constant columns, dtypes, ...).
- Responsible missing-value imputation (median/mode) that preserves meaningful zeros.
- Outlier detection (IQR + Z-score) — outliers are reported/visualized, not blindly deleted.
- Rich EDA: distribution plots, time-series plots, relationship scatter plots, correlation heatmap.
- Time-based analysis: hourly/daily/weekday-vs-weekend/monthly patterns, peak/low periods.
- Statistical analysis: Pearson & Spearman correlation with p-values and significance flags.
- Leakage-free feature engineering: time features + lag/rolling features built only from past values.
- Anomaly detection with Isolation Forest, with an honest discussion of possible causes.
- Multi-model training: Linear Regression, Random Forest, Gradient Boosting, XGBoost (optional, graceful fallback).
- Chronological train/test split when a timestamp exists (else a fixed-seed random split).
- Objective model evaluation (MAE, RMSE, R², MAPE) and dynamic best-model selection.
- Feature importance ranking + SHAP explainability with automatic fallback if SHAP is unavailable.
- Automatic Markdown research report generation using only real computed values.
- Optional Streamlit dashboard.
- Full error handling — the pipeline never crashes with a raw traceback for common issues.

## Methodology

`main.py` runs a 10-stage pipeline: Load → Validate → Clean → EDA/Time analysis → Statistical analysis → Feature
engineering → Anomaly detection → Train models → Evaluate models & Explainability → Generate report. Every stage
writes its outputs to the `outputs/` folder and logs a clear summary to the terminal.

## Project Architecture

```text
smart_building_iot_analysis/
│
├── data/
│   ├── raw/                 <- put your dataset here
│   └── processed/           <- cleaned dataset is saved here automatically
│
├── notebooks/
│   └── smart_building_analysis.ipynb
│
├── src/
│   ├── __init__.py
│   ├── utils.py              (logging, folder helpers, column detection)
│   ├── data_loader.py
│   ├── data_cleaning.py
│   ├── eda.py
│   ├── time_analysis.py
│   ├── statistical_analysis.py
│   ├── feature_engineering.py
│   ├── anomaly_detection.py
│   ├── model_training.py
│   ├── evaluation.py
│   ├── explainability.py
│   └── report_generator.py
│
├── outputs/
│   ├── figures/
│   ├── models/
│   ├── tables/
│   └── reports/
│
├── config/
│   └── config.py
│
├── main.py
├── dashboard.py               (optional Streamlit dashboard)
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

Open **VS Code** in this folder (`smart_building_iot_analysis/`), open a terminal (`` Ctrl+` ``), then run:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

> If `pip install xgboost` or `pip install shap` fails on your machine, you can remove those two lines from
> `requirements.txt` and reinstall — the project automatically falls back to scikit-learn models and native
> feature importance without crashing.

## Dataset Placement

Place your dataset file here:

```text
data/raw/your_dataset.csv
```

(`.xlsx` and `.xls` are also supported.) No renaming or code changes are required — the program automatically
finds and analyzes it. If you don't have a dataset yet, just run the project: a synthetic demo dataset will be
generated automatically so you can see everything working end-to-end.

## Running the Project

```bash
python main.py
```

This prints a clean, staged progress log to the terminal and writes every output listed below.

## Dashboard (optional)

After running `python main.py` at least once:

```bash
streamlit run dashboard.py
```

## Output Structure

| Output | Description |
|---|---|
| `outputs/tables/data_quality_report.csv` | Per-column data-quality summary |
| `outputs/tables/outlier_report.csv` | IQR/Z-score outlier counts per column |
| `outputs/tables/correlation_analysis.csv` | Pearson/Spearman correlation + p-values vs energy |
| `outputs/tables/anomaly_results.csv` | Isolation Forest anomaly labels & scores |
| `outputs/tables/model_comparison.csv` | MAE/RMSE/R²/MAPE for every trained model |
| `outputs/tables/feature_importance.csv` | Ranked feature importance across models |
| `outputs/tables/shap_feature_importance.csv` | SHAP-based importance (if SHAP succeeded) |
| `outputs/figures/*.png` | Distribution, time-series, relationship, correlation, time-pattern, anomaly, model-comparison, feature-importance and SHAP plots |
| `outputs/models/*.joblib` | Trained model files |
| `outputs/reports/final_analysis_report.md` | Full automatically generated research report |
| `data/processed/cleaned_dataset.csv` | Cleaned dataset used for modeling/dashboard |

## Research Questions

- **RQ1:** What are the major relationships between IoT environmental parameters and building energy consumption?
- **RQ2:** Which environmental/operational parameters have the strongest association with energy consumption?
- **RQ3:** Can machine-learning models predict building energy consumption using IoT parameters?
- **RQ4:** Can anomaly detection identify unusual energy-consumption patterns?
- **RQ5:** Which ML model provides the most accurate predictions for this dataset?

All five are answered automatically, using real computed results, in Section 15 of
`outputs/reports/final_analysis_report.md`.

## Results

Results depend entirely on the dataset you provide (or the synthetic demo dataset if none is supplied). Check
`outputs/tables/model_comparison.csv` and `outputs/reports/final_analysis_report.md` after running `main.py` for
your dataset's actual numbers.

## Limitations

- Results are limited by dataset size, sensor quality, and temporal coverage.
- IoT sensor data may contain noise or calibration drift.
- Correlation does not imply causation — this is observational data.
- SHAP explainability depends on library compatibility; a feature-importance fallback is used if it fails.
- No external weather dataset is integrated unless present in your own data.

## Future Scope

- Real-time IoT streaming and MQTT integration.
- Edge computing for on-device anomaly detection.
- Reinforcement learning for adaptive HVAC optimization.
- Digital twin simulation of the building.
- Cloud deployment and continuous monitoring.
- Automated energy-saving recommendations.
- Federated learning for privacy-preserving multi-building analytics.
