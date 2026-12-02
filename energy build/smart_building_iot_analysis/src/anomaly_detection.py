"""
anomaly_detection.py
=====================
Multivariate anomaly detection using Isolation Forest over every available
IoT parameter (energy, temperature, humidity, occupancy, CO2, light, ...).

An anomaly flagged here does NOT automatically mean equipment failure.
Possible interpretations include:
- unusual occupancy or a special event
- a sensor fault or communication error
- unusually extreme weather driving HVAC demand
- an operational/maintenance change

The interpretation must be validated by a facility expert; this module
only provides a statistically-grounded starting point for investigation.
"""

import os

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config import config
from src.utils import setup_logging

logger = setup_logging()


def detect_anomalies(df: pd.DataFrame, detected_columns: dict) -> tuple:
    """
    Run Isolation Forest on the available numeric IoT features.

    Returns
    -------
    df_with_anomalies : pd.DataFrame (adds 'anomaly_label' and 'anomaly_score')
    summary : dict with anomaly_count, anomaly_percent, features_used
    """
    candidate_keys = ["energy", "temperature", "humidity", "co2", "occupancy", "light"]
    feature_cols = [
        detected_columns[k]
        for k in candidate_keys
        if detected_columns.get(k) and detected_columns[k] in df.columns
    ]
    feature_cols = [c for c in feature_cols if pd.api.types.is_numeric_dtype(df[c])]

    df = df.copy()
    summary = {"available": False, "features_used": feature_cols}

    if len(feature_cols) < 1:
        logger.info(
            "\nSkipping anomaly detection - no numeric IoT feature columns available."
        )
        df["anomaly_label"] = np.nan
        df["anomaly_score"] = np.nan
        return df, summary

    model_df = df[feature_cols].dropna()
    if len(model_df) < 20:
        logger.info(
            f"\nSkipping anomaly detection - only {len(model_df)} complete rows "
            "available (need at least 20)."
        )
        df["anomaly_label"] = np.nan
        df["anomaly_score"] = np.nan
        return df, summary

    logger.info(f"\nRunning Isolation Forest anomaly detection using: {feature_cols}")
    iso_forest = IsolationForest(
        n_estimators=200,
        contamination=config.ISOLATION_FOREST_CONTAMINATION,
        random_state=config.RANDOM_SEED,
    )
    predictions = iso_forest.fit_predict(model_df)  # -1 = anomaly, 1 = normal
    scores = iso_forest.decision_function(model_df)  # higher = more normal

    df["anomaly_label"] = np.nan
    df["anomaly_score"] = np.nan
    df.loc[model_df.index, "anomaly_label"] = np.where(predictions == -1, "Anomaly", "Normal")
    df.loc[model_df.index, "anomaly_score"] = scores

    n_anomalies = int((predictions == -1).sum())
    pct_anomalies = round(n_anomalies / len(model_df) * 100, 2)

    summary.update(
        {
            "available": True,
            "n_rows_analyzed": len(model_df),
            "anomaly_count": n_anomalies,
            "anomaly_percent": pct_anomalies,
        }
    )

    logger.info(f"  Rows analyzed       : {len(model_df)}")
    logger.info(f"  Anomalies detected  : {n_anomalies} ({pct_anomalies}%)")

    out_path = os.path.join(config.TABLES_DIR, "anomaly_results.csv")
    export_cols = feature_cols + ["anomaly_label", "anomaly_score"]
    ts_col = detected_columns.get("timestamp")
    if ts_col and ts_col in df.columns:
        export_cols = [ts_col] + export_cols
    df.loc[model_df.index, export_cols].to_csv(out_path, index=False)
    logger.info(f"  Anomaly results saved -> {out_path}")

    _plot_anomalies(df, detected_columns)

    logger.info(
        "  Interpretation note: an anomaly may reflect unusual occupancy, a "
        "special event, sensor error, extreme weather, or an operational "
        "change - NOT necessarily equipment failure."
    )

    return df, summary


def _plot_anomalies(df: pd.DataFrame, detected_columns: dict):
    """Plot energy over time (or index) highlighting normal vs anomalous points."""
    energy_col = detected_columns.get("energy")
    if energy_col is None or energy_col not in df.columns:
        return

    ts_col = detected_columns.get("timestamp")
    x = df[ts_col] if ts_col and ts_col in df.columns else df.index

    mask_valid = df["anomaly_label"].notna()
    normal = df[mask_valid & (df["anomaly_label"] == "Normal")]
    anomalous = df[mask_valid & (df["anomaly_label"] == "Anomaly")]

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(x, df[energy_col], color="lightgray", linewidth=0.7, zorder=1, label="Energy trend")
    ax.scatter(
        normal[ts_col] if ts_col else normal.index,
        normal[energy_col],
        s=10,
        color="#4C72B0",
        label="Normal",
        zorder=2,
    )
    ax.scatter(
        anomalous[ts_col] if ts_col else anomalous.index,
        anomalous[energy_col],
        s=28,
        color="#C44E52",
        label="Anomaly",
        zorder=3,
    )
    ax.set_title("Energy Consumption Over Time - Normal vs Anomalous Points")
    ax.set_xlabel("Time" if ts_col else "Row Index")
    ax.set_ylabel("Energy Consumption")
    ax.legend()
    fig.autofmt_xdate()
    path = os.path.join(config.FIGURES_DIR, "anomaly_detection_energy.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  Saved figure -> {path}")
