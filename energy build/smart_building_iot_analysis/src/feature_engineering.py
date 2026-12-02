"""
feature_engineering.py
=======================
Creates time-based features and, when the timestamp frequency makes it
meaningful, lag/rolling statistical features for the energy target.

DATA LEAKAGE PREVENTION (very important for time-dependent energy data):
--------------------------------------------------------------------------
- Lag features (`lag_1`, `lag_24`) and rolling features (`rolling_mean_*`,
  `rolling_std_*`) are built using `.shift()` so that, for every row, only
  information strictly BEFORE that timestamp is used.
- The rolling window itself is also shifted by 1 step before being used as
  a feature, so the current/target value is never included in its own
  rolling statistic.
- No feature is ever calculated using values that occur AFTER the row it
  describes. This guarantees that the model never "sees the future"
  during training, which would produce artificially inflated performance
  that could not be reproduced in real deployment.
"""

import numpy as np
import pandas as pd

from src.utils import setup_logging

logger = setup_logging()


def add_time_features(df: pd.DataFrame, timestamp_col: str) -> pd.DataFrame:
    """Extract calendar features from the timestamp column."""
    if timestamp_col is None or timestamp_col not in df.columns:
        return df

    df = df.copy()
    ts = df[timestamp_col]
    df["hour"] = ts.dt.hour
    df["day"] = ts.dt.day
    df["month"] = ts.dt.month
    df["year"] = ts.dt.year
    df["day_of_week"] = ts.dt.dayofweek  # Monday=0
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
    df["week_number"] = ts.dt.isocalendar().week.astype(int)

    logger.info(
        "  Added time features: hour, day, month, year, day_of_week, "
        "is_weekend, week_number."
    )
    return df


def add_lag_rolling_features(
    df: pd.DataFrame, timestamp_col: str, target_col: str, min_rows_for_lag: int = 48
) -> pd.DataFrame:
    """
    Add lag_1, lag_24 and rolling mean/std features for the energy target,
    using only past values (see module docstring for leakage prevention).

    Lag/rolling features are only added when:
    - a timestamp column exists (so "past" is well defined), AND
    - the dataset has enough rows to make a lag_24 (24-step) feature
      meaningful.
    """
    if timestamp_col is None or target_col is None or target_col not in df.columns:
        logger.info(
            "  Skipping lag/rolling features - timestamp or energy column missing."
        )
        return df

    if len(df) < min_rows_for_lag:
        logger.info(
            f"  Skipping lag/rolling features - only {len(df)} rows available "
            f"(need at least {min_rows_for_lag} for meaningful lag features)."
        )
        return df

    df = df.sort_values(timestamp_col).reset_index(drop=True).copy()

    df["lag_1"] = df[target_col].shift(1)
    df["lag_24"] = df[target_col].shift(24)

    # shift(1) BEFORE rolling so the current row's own value is excluded
    df["rolling_mean_3"] = df[target_col].shift(1).rolling(window=3, min_periods=1).mean()
    df["rolling_std_3"] = df[target_col].shift(1).rolling(window=3, min_periods=1).std()
    df["rolling_mean_24"] = df[target_col].shift(1).rolling(window=24, min_periods=1).mean()

    n_before = len(df)
    df = df.dropna(subset=["lag_1", "lag_24"]).reset_index(drop=True)
    dropped = n_before - len(df)

    logger.info(
        "  Added leakage-safe lag/rolling features: lag_1, lag_24, "
        "rolling_mean_3, rolling_std_3, rolling_mean_24."
    )
    if dropped:
        logger.info(
            f"  Dropped {dropped} initial rows that lack sufficient history "
            "for lag features (unavoidable at the start of a time series)."
        )
    return df


def engineer_features(df: pd.DataFrame, detected_columns: dict) -> pd.DataFrame:
    """Run the full feature-engineering pipeline."""
    logger.info("\nEngineering features...")
    ts_col = detected_columns.get("timestamp")
    energy_col = detected_columns.get("energy")

    df = add_time_features(df, ts_col)
    df = add_lag_rolling_features(df, ts_col, energy_col)
    return df
