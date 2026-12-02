"""
eda.py
======
Exploratory Data Analysis: distribution plots, time-series plots,
relationship (scatter) plots and a correlation heatmap.

Every plot is only generated if the columns it needs actually exist in the
dataset, so the pipeline degrades gracefully for datasets that don't
contain every possible IoT parameter.
"""

import os

import matplotlib

matplotlib.use("Agg")  # headless backend - safe for script/CI execution
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from config import config
from src.utils import setup_logging

logger = setup_logging()
sns.set_theme(style="whitegrid")

NICE_LABELS = {
    "energy": "Energy Consumption",
    "temperature": "Temperature",
    "humidity": "Humidity",
    "co2": "CO2 Level",
    "occupancy": "Occupancy",
    "light": "Light Intensity",
    "hvac": "HVAC Status",
}


def _savefig(fig, filename: str):
    path = os.path.join(config.FIGURES_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  Saved figure -> {path}")


def plot_distributions(df: pd.DataFrame, detected_columns: dict):
    """Histogram + KDE for every detected numeric IoT parameter."""
    logger.info("\nGenerating distribution plots...")
    for key, label in NICE_LABELS.items():
        col = detected_columns.get(key)
        if col is None or col not in df.columns or not pd.api.types.is_numeric_dtype(df[col]):
            continue
        fig, ax = plt.subplots(figsize=(7, 4.5))
        sns.histplot(df[col].dropna(), kde=True, color="#4C72B0", ax=ax)
        ax.set_title(f"Distribution of {label}")
        ax.set_xlabel(label)
        ax.set_ylabel("Frequency")
        _savefig(fig, f"distribution_{key}.png")


def plot_time_series(df: pd.DataFrame, detected_columns: dict):
    """Line plots of each parameter over time (only if timestamp exists)."""
    ts_col = detected_columns.get("timestamp")
    if ts_col is None or ts_col not in df.columns:
        logger.info("\nSkipping time-series plots - no timestamp column detected.")
        return

    logger.info("\nGenerating time-series plots...")
    for key, label in NICE_LABELS.items():
        col = detected_columns.get(key)
        if col is None or col not in df.columns or not pd.api.types.is_numeric_dtype(df[col]):
            continue
        fig, ax = plt.subplots(figsize=(10, 4.5))
        ax.plot(df[ts_col], df[col], color="#55A868", linewidth=0.8)
        ax.set_title(f"{label} Over Time")
        ax.set_xlabel("Time")
        ax.set_ylabel(label)
        fig.autofmt_xdate()
        _savefig(fig, f"timeseries_{key}.png")


def plot_relationships(df: pd.DataFrame, detected_columns: dict):
    """Scatter plots of energy vs every other detected environmental parameter."""
    energy_col = detected_columns.get("energy")
    if energy_col is None:
        logger.info("\nSkipping relationship plots - no energy column detected.")
        return

    logger.info("\nGenerating relationship plots (Energy vs other parameters)...")
    for key, label in NICE_LABELS.items():
        if key == "energy":
            continue
        col = detected_columns.get(key)
        if col is None or col not in df.columns or not pd.api.types.is_numeric_dtype(df[col]):
            continue
        fig, ax = plt.subplots(figsize=(7, 5))
        sns.scatterplot(x=df[col], y=df[energy_col], alpha=0.4, s=18, ax=ax, color="#C44E52")
        sns.regplot(
            x=df[col], y=df[energy_col], scatter=False, ax=ax, color="black", line_kws={"linewidth": 1.5}
        )
        ax.set_title(f"Energy Consumption vs {label}")
        ax.set_xlabel(label)
        ax.set_ylabel("Energy Consumption")
        _savefig(fig, f"relationship_energy_vs_{key}.png")


def plot_correlation_heatmap(df: pd.DataFrame):
    """Pearson correlation heatmap across all numeric columns."""
    numeric_df = df.select_dtypes(include=np.number)
    numeric_df = numeric_df.loc[:, numeric_df.nunique() > 1]
    if numeric_df.shape[1] < 2:
        logger.info("\nSkipping correlation heatmap - fewer than 2 usable numeric columns.")
        return

    logger.info("\nGenerating correlation heatmap...")
    corr = numeric_df.corr(method="pearson")
    fig, ax = plt.subplots(figsize=(max(6, len(corr) * 0.9), max(5, len(corr) * 0.8)))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax, square=True)
    ax.set_title("Pearson Correlation Heatmap - Numerical IoT Parameters")
    _savefig(fig, "correlation_heatmap.png")


def run_eda(df: pd.DataFrame, detected_columns: dict):
    """Run the complete EDA suite."""
    plot_distributions(df, detected_columns)
    plot_time_series(df, detected_columns)
    plot_relationships(df, detected_columns)
    plot_correlation_heatmap(df)
