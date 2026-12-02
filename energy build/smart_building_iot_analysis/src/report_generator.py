"""
report_generator.py
====================
Builds the final Markdown research report using ONLY values that were
actually computed earlier in the pipeline (passed in via the `context`
dictionary from main.py). No numbers are invented.
"""

import os
from datetime import datetime

from config import config
from src.utils import setup_logging

logger = setup_logging()


def _fmt(value, default="Not available"):
    if value is None or value == "":
        return default
    return value


def generate_report(context: dict) -> str:
    """Render final_analysis_report.md from the computed pipeline context."""
    df_shape = context["df_shape"]
    detected_columns = context["detected_columns"]
    source_description = context["source_description"]
    cleaning_summary = context["cleaning_summary"]
    correlation_df = context["correlation_df"]
    time_results = context["time_results"]
    anomaly_summary = context["anomaly_summary"]
    model_results_df = context["model_results_df"]
    best_model_name = context["best_model_name"]
    feature_importance_df = context["feature_importance_df"]
    shap_success = context["shap_success"]
    split_method = context["split_method"]
    feature_cols = context["feature_cols"]
    n_train = context["n_train"]
    n_test = context["n_test"]

    energy_col = detected_columns.get("energy")
    ts_col = detected_columns.get("timestamp")

    top_corr_lines = ""
    if correlation_df is not None and not correlation_df.empty:
        for _, row in correlation_df.head(5).iterrows():
            sig = "statistically significant" if row["pearson_significant_at_0.05"] else "not statistically significant"
            top_corr_lines += (
                f"- **{row['feature']}**: Pearson r = {row['pearson_correlation']} "
                f"(p = {row['pearson_p_value']}, {sig}); "
                f"Spearman rho = {row['spearman_correlation']}\n"
            )
    else:
        top_corr_lines = "Correlation analysis could not be performed (no energy column detected).\n"

    if model_results_df is not None and not model_results_df.empty:
        model_table_lines = "| Model | MAE | RMSE | R2 | MAPE (%) |\n|---|---|---|---|---|\n"
        for _, row in model_results_df.iterrows():
            model_table_lines += (
                f"| {row['model']} | {row['MAE']} | {row['RMSE']} | {row['R2']} | {row['MAPE_percent']} |\n"
            )
    else:
        model_table_lines = "No models could be trained (energy column missing or insufficient data).\n"

    if feature_importance_df is not None and not feature_importance_df.empty:
        top_feature = feature_importance_df.iloc[0]["feature"]
        top_feature_score = round(feature_importance_df.iloc[0]["average_importance"], 4)
        feature_importance_note = (
            f"The feature with the highest average importance across models is "
            f"**{top_feature}** (average importance = {top_feature_score})."
        )
    else:
        feature_importance_note = "Feature importance could not be computed."

    anomaly_text = "Anomaly detection was not performed (insufficient numeric features or samples)."
    if anomaly_summary.get("available"):
        anomaly_text = (
            f"Isolation Forest analyzed {anomaly_summary['n_rows_analyzed']} complete records using the "
            f"features {anomaly_summary['features_used']}, and flagged "
            f"**{anomaly_summary['anomaly_count']} anomalies ({anomaly_summary['anomaly_percent']}% of analyzed rows)**. "
            "These points represent statistically unusual combinations of IoT sensor readings and may correspond to "
            "unusual occupancy, special events, sensor faults, extreme weather-driven HVAC demand, or operational "
            "changes. They should be investigated by facility staff rather than assumed to be equipment failure."
        )

    time_text = "No timestamp column was detected, so time-based analysis was not performed."
    if time_results.get("available"):
        time_text = (
            f"The dataset spans **{time_results['span_days']} days** "
            f"({time_results['start_date']} to {time_results['end_date']}). "
            f"The peak average-energy hour is **{time_results['peak_hour']}:00** and the lowest is "
            f"**{time_results['lowest_hour']}:00**. Average weekday energy consumption is "
            f"{time_results['weekday_avg_energy']} versus {time_results['weekend_avg_energy']} on weekends."
        )
        if not time_results.get("monthly_pattern_available"):
            time_text += (
                " Monthly/seasonal patterns are NOT reported because the dataset's temporal coverage is too short "
                "for reliable monthly conclusions."
            )

    limitations = [
        f"The dataset contains {df_shape[0]} rows and {df_shape[1]} columns; results should be interpreted with this "
        "sample size in mind.",
        "The data originates from IoT sensors, which may include noise, calibration drift, or transmission errors "
        "that were not fully correctable during preprocessing.",
        "All relationships reported are statistical associations (correlations); they do NOT establish causation.",
        "This is observational data — no controlled experiment was performed, so confounding variables may exist.",
    ]
    if cleaning_summary.get("invalid_timestamps_removed", 0) > 0:
        limitations.append(
            f"{cleaning_summary['invalid_timestamps_removed']} rows had invalid/unparseable timestamps and were removed."
        )
    if not time_results.get("available"):
        limitations.append("No timestamp column was detected, preventing any time-based or seasonal analysis.")
    elif not time_results.get("monthly_pattern_available"):
        limitations.append("The temporal coverage of the dataset was too short to support monthly/seasonal analysis.")
    if not shap_success:
        limitations.append(
            "SHAP explainability was unavailable or failed in this environment; native feature importance was used "
            "as a fallback."
        )
    if detected_columns.get("energy") is None:
        limitations.append("No energy/power column could be detected, so predictive modeling could not be performed.")

    limitations_text = "\n".join(f"- {item}" for item in limitations)

    report = f"""# Smart Building IoT Energy Analysis - Final Research Report

*Automatically generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} from actual pipeline results.*

## 1. Abstract

This report presents a data-driven analysis of an IoT-based smart-building dataset containing energy and
environmental parameters. The study performs data-quality assessment, exploratory data analysis, statistical
correlation analysis, time-based analysis, anomaly detection, and predictive modeling to understand and forecast
building energy consumption. All figures in this report were computed directly from the dataset described below;
no results have been fabricated.

## 2. Introduction

Smart buildings integrate IoT sensors (energy meters, temperature, humidity, CO2, occupancy, and lighting sensors)
to enable data-driven facility management. Analyzing this sensor data can reveal consumption patterns, unusual
events, and predictive relationships that support energy optimization strategies.

## 3. Problem Statement

Building operators often lack systematic, quantitative insight into how environmental and operational conditions
drive energy consumption, and into which periods or events represent abnormal usage. This project addresses that
gap using exploratory, statistical, and machine-learning techniques.

## 4. Objectives

1. Automatically load and validate the IoT dataset regardless of exact column naming.
2. Assess data quality and handle missing values/outliers responsibly.
3. Explore relationships between environmental parameters and energy consumption.
4. Quantify statistical associations (Pearson/Spearman correlation).
5. Analyze temporal consumption patterns.
6. Detect anomalous consumption events using Isolation Forest.
7. Build and compare multiple regression models to predict energy consumption.
8. Interpret model behavior using feature importance and SHAP (where available).

## 5. Dataset Description

- **Source file:** {source_description}
- **Rows:** {df_shape[0]}
- **Columns:** {df_shape[1]}
- **Detected energy column:** {_fmt(energy_col)}
- **Detected timestamp column:** {_fmt(ts_col)}
- **Detected environmental columns:** { {k: v for k, v in detected_columns.items() if v and k not in ('energy', 'timestamp')} }

## 6. Data Preprocessing

- Duplicate rows removed: {cleaning_summary.get('duplicate_rows_removed', 0)}
- Rows removed due to invalid timestamps: {cleaning_summary.get('invalid_timestamps_removed', 0)}
- Missing values were imputed using the median (numeric columns) or mode (categorical columns); genuine zero
  readings (e.g. zero occupancy, zero energy draw) were preserved rather than overwritten.
- Final cleaned dataset size: {cleaning_summary.get('final_rows', 'N/A')} rows.
- Outliers were identified using IQR and Z-score methods (see `outputs/tables/outlier_report.csv`) but were
  **retained** in the dataset, since unusually high/low readings can reflect genuine building events rather than
  data errors.

## 7. Exploratory Data Analysis

Distribution plots, time-series plots, relationship (scatter) plots, and a Pearson correlation heatmap were
generated for every detected numeric IoT parameter and saved to `outputs/figures/`. Plots were only produced for
columns that were actually detected in the dataset.

## 8. Statistical Analysis

Pearson and Spearman correlation coefficients (with p-values) were computed between energy consumption and every
other numeric parameter. Top associations (by absolute Pearson correlation):

{top_corr_lines}
**Correlation does not imply causation.** These results describe statistical association only, based on
observational IoT data.

## 9. Time-Based Analysis

{time_text}

## 10. Anomaly Detection

{anomaly_text}

## 11. Feature Engineering

Time-based features (hour, day, month, day_of_week, is_weekend, week_number) were derived from the timestamp
column when available. Lag (`lag_1`, `lag_24`) and rolling-statistics features were added only when the dataset
had a timestamp and enough historical rows to make them meaningful. All lag/rolling features were computed using
`.shift()` so that only values strictly BEFORE the current row were used — preventing data leakage from the future
into the training features.

## 12. Machine Learning Methodology

- **Target variable:** {_fmt(energy_col)}
- **Features used:** {feature_cols if feature_cols else 'N/A'}
- **Train/test split:** {split_method}
- **Training samples:** {n_train}    **Testing samples:** {n_test}
- **Models trained:** {list(model_results_df['model']) if model_results_df is not None and not model_results_df.empty else 'None'}

## 13. Model Evaluation

Primary selection metric: **{config.PRIMARY_METRIC}** (lower is better). Secondary metrics: {config.SECONDARY_METRICS}.

{model_table_lines}
**Best performing model (based on actual test-set results): {_fmt(best_model_name)}**

Supporting figures: `outputs/figures/model_comparison.png`, `outputs/figures/actual_vs_predicted_best_model.png`.

## 14. Explainable AI

{feature_importance_note}

SHAP explainability {"completed successfully" if shap_success else "was unavailable/failed in this environment and native feature importance was used as a fallback"}.
See `outputs/tables/feature_importance.csv` and, if available, `outputs/tables/shap_feature_importance.csv` and
`outputs/figures/shap_summary_plot.png`.

## 15. Research Questions and Findings

**RQ1 — Relationships between IoT environmental parameters and energy consumption:**
See Section 8 (Statistical Analysis) and the correlation heatmap in `outputs/figures/correlation_heatmap.png`.

**RQ2 — Strongest associated parameters:**
{top_corr_lines if correlation_df is not None and not correlation_df.empty else 'Not determinable - energy column missing.'}

**RQ3 — Can ML models predict energy consumption from IoT parameters?**
{"Yes — the trained models achieved the metrics reported in Section 13 on unseen test data." if model_results_df is not None and not model_results_df.empty else "Could not be evaluated - insufficient data or missing energy column."}

**RQ4 — Can anomaly detection identify unusual consumption patterns?**
{anomaly_text}

**RQ5 — Which model gives the most accurate predictions?**
{f"'{best_model_name}' achieved the lowest {config.PRIMARY_METRIC} on the held-out test set (see Section 13)." if best_model_name else "Not determinable - no models were successfully trained."}

## 16. Limitations

{limitations_text}

## 17. Future Scope

- Real-time IoT data streaming and processing (e.g. MQTT-based ingestion).
- Edge computing for on-device anomaly detection.
- Reinforcement learning for adaptive HVAC control.
- Digital twin simulation of the building for what-if energy analysis.
- Cloud deployment of the trained models for continuous monitoring.
- Automated, actionable energy-saving recommendations for facility managers.
- Federated learning across multiple buildings for privacy-preserving benchmarking.

## 18. Conclusion

This project demonstrates an end-to-end, reproducible pipeline for analyzing IoT-based smart-building data —
from automatic dataset/column detection through cleaning, exploratory and statistical analysis, temporal analysis,
anomaly detection, predictive modeling, and explainable AI. All findings above were generated directly from the
supplied dataset ({source_description}) and the actual computations performed by this pipeline.
"""

    report_path = os.path.join(config.REPORTS_DIR, "final_analysis_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    logger.info(f"\nFinal research report saved -> {report_path}")
    return report_path
