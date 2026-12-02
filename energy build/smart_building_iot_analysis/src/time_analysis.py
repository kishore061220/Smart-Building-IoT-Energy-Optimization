"""
time_analysis.py
================
Time-based aggregation analysis of energy consumption: hourly pattern,
weekday vs weekend, monthly pattern, and identification of peak / low
energy periods. Only runs when a timestamp and an energy column are both
available, and only claims patterns supported by the actual temporal
coverage of the dataset.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from config import config
from src.utils import setup_logging

logger = setup_logging()
sns.set_theme(style="whitegrid")


def _savefig(fig, filename: str):
    path = os.path.join(config.FIGURES_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  Saved figure -> {path}")


def run_time_analysis(df: pd.DataFrame, detected_columns: dict) -> dict:
    """Return a dictionary of computed time-based statistics for the report."""
    ts_col = detected_columns.get("timestamp")
    energy_col = detected_columns.get("energy")
    results = {"available": False}

    if ts_col is None or energy_col is None or ts_col not in df.columns:
        logger.info(
            "\nSkipping time-based analysis - timestamp and/or energy "
            "column not available."
        )
        return results

    df = df.copy()
    span_days = (df[ts_col].max() - df[ts_col].min()).days
    results["available"] = True
    results["span_days"] = span_days
    results["start_date"] = str(df[ts_col].min())
    results["end_date"] = str(df[ts_col].max())

    if span_days < 2:
        logger.info(
            "\nNOTE: Dataset covers less than 2 days - hourly/weekday "
            "patterns will be reported, but monthly/seasonal claims are "
            "NOT made due to insufficient temporal coverage."
        )

    hourly = df.groupby(df[ts_col].dt.hour)[energy_col].mean()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    hourly.plot(kind="bar", ax=ax, color="#4C72B0")
    ax.set_title("Average Energy Consumption by Hour of Day")
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Average Energy Consumption")
    _savefig(fig, "time_hourly_energy_pattern.png")
    results["peak_hour"] = int(hourly.idxmax())
    results["lowest_hour"] = int(hourly.idxmin())

    weekday_names = {0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri", 5: "Sat", 6: "Sun"}
    daily = df.groupby(df[ts_col].dt.dayofweek)[energy_col].mean()
    daily.index = daily.index.map(weekday_names)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    daily.plot(kind="bar", ax=ax, color="#55A868")
    ax.set_title("Average Energy Consumption by Day of Week")
    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Average Energy Consumption")
    _savefig(fig, "time_daily_energy_pattern.png")

    is_weekend = df[ts_col].dt.dayofweek >= 5
    weekend_mean = df.loc[is_weekend, energy_col].mean()
    weekday_mean = df.loc[~is_weekend, energy_col].mean()
    results["weekday_avg_energy"] = round(float(weekday_mean), 3) if pd.notna(weekday_mean) else None
    results["weekend_avg_energy"] = round(float(weekend_mean), 3) if pd.notna(weekend_mean) else None

    fig, ax = plt.subplots(figsize=(5, 4.5))
    sns.barplot(
        x=["Weekday", "Weekend"], y=[weekday_mean, weekend_mean], ax=ax, palette=["#4C72B0", "#C44E52"]
    )
    ax.set_title("Weekday vs Weekend Average Energy Consumption")
    ax.set_ylabel("Average Energy Consumption")
    _savefig(fig, "time_weekday_vs_weekend.png")

    if span_days >= 60:
        monthly = df.groupby(df[ts_col].dt.month)[energy_col].mean()
        fig, ax = plt.subplots(figsize=(8, 4.5))
        monthly.plot(kind="bar", ax=ax, color="#8172B2")
        ax.set_title("Average Energy Consumption by Month")
        ax.set_xlabel("Month")
        ax.set_ylabel("Average Energy Consumption")
        _savefig(fig, "time_monthly_energy_pattern.png")
        results["monthly_pattern_available"] = True
    else:
        results["monthly_pattern_available"] = False
        logger.info(
            "  Monthly pattern chart skipped - dataset spans "
            f"{span_days} days, too short to draw reliable monthly conclusions."
        )

    logger.info("\nTime-Based Analysis Summary")
    logger.info("-" * 50)
    logger.info(f"  Data spans          : {results['start_date']} to {results['end_date']} ({span_days} days)")
    logger.info(f"  Peak energy hour    : {results['peak_hour']}:00")
    logger.info(f"  Lowest energy hour  : {results['lowest_hour']}:00")
    logger.info(f"  Weekday average     : {results['weekday_avg_energy']}")
    logger.info(f"  Weekend average     : {results['weekend_avg_energy']}")
    logger.info("-" * 50)

    return results
