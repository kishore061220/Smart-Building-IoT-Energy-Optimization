"""
data_cleaning.py
================
- Data quality analysis (missing values, duplicates, dtypes, ...)
- Missing value handling (numeric -> median, categorical -> mode)
- Timestamp parsing and chronological sorting
- Outlier detection using IQR and Z-score (detection & reporting only -
  outliers are NOT silently deleted because unusual energy readings can be
  real and meaningful events in a smart building).
"""

import os

import numpy as np
import pandas as pd

from config import config
from src.utils import setup_logging

logger = setup_logging()


# ---------------------------------------------------------------------------
# DATA QUALITY REPORT
# ---------------------------------------------------------------------------
def generate_data_quality_report(df: pd.DataFrame) -> pd.DataFrame:
    """Build a per-column data-quality summary and also log overall stats."""
    n_rows, n_cols = df.shape
    n_duplicates = int(df.duplicated().sum())

    logger.info("\nData Quality Overview")
    logger.info("-" * 50)
    logger.info(f"  Rows                : {n_rows}")
    logger.info(f"  Columns             : {n_cols}")
    logger.info(f"  Duplicate rows      : {n_duplicates}")

    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
    datetime_cols = df.select_dtypes(include="datetime").columns.tolist()
    categorical_cols = [
        c for c in df.columns if c not in numeric_cols and c not in datetime_cols
    ]

    logger.info(f"  Numerical columns   : {len(numeric_cols)}")
    logger.info(f"  Categorical columns : {len(categorical_cols)}")
    logger.info(f"  Datetime columns    : {len(datetime_cols)}")

    records = []
    for col in df.columns:
        missing = int(df[col].isna().sum())
        n_unique = int(df[col].nunique(dropna=True))
        is_constant = n_unique <= config.CONSTANT_COLUMN_THRESHOLD
        records.append(
            {
                "column": col,
                "dtype": str(df[col].dtype),
                "missing_values": missing,
                "missing_percent": round(missing / n_rows * 100, 2) if n_rows else 0,
                "unique_values": n_unique,
                "is_constant": is_constant,
                "min": df[col].min() if col in numeric_cols else "",
                "max": df[col].max() if col in numeric_cols else "",
            }
        )

    report_df = pd.DataFrame(records)

    constant_cols = report_df.loc[report_df["is_constant"], "column"].tolist()
    if constant_cols:
        logger.info(f"  Constant columns    : {constant_cols}")
    else:
        logger.info("  Constant columns    : none")

    high_missing = report_df.loc[report_df["missing_percent"] > 30, "column"].tolist()
    if high_missing:
        logger.info(f"  Columns with >30% missing values: {high_missing}")

    out_path = os.path.join(config.TABLES_DIR, "data_quality_report.csv")
    report_df.to_csv(out_path, index=False)
    logger.info(f"  Data quality report saved -> {out_path}")
    logger.info("-" * 50)

    return report_df


# ---------------------------------------------------------------------------
# TIMESTAMP HANDLING
# ---------------------------------------------------------------------------
def parse_and_sort_timestamp(df: pd.DataFrame, timestamp_col: str):
    """Safely parse a timestamp column, drop unparsable rows, sort by time."""
    if timestamp_col is None or timestamp_col not in df.columns:
        return df, 0

    before = len(df)
    df = df.copy()
    df[timestamp_col] = pd.to_datetime(df[timestamp_col], errors="coerce")
    invalid = int(df[timestamp_col].isna().sum())
    if invalid > 0:
        df = df.dropna(subset=[timestamp_col])
        logger.info(
            f"  Removed {invalid} rows with invalid/unparseable timestamps "
            f"({invalid / before * 100:.2f}% of data)."
        )
    df = df.sort_values(timestamp_col).reset_index(drop=True)
    return df, invalid


# ---------------------------------------------------------------------------
# MISSING VALUE HANDLING
# ---------------------------------------------------------------------------
def handle_missing_values(df: pd.DataFrame, detected_columns: dict) -> pd.DataFrame:
    """
    Numerical columns  -> median imputation (robust to outliers).
    Categorical columns -> mode imputation.

    Columns tied to occupancy/energy/light keep zero as a legitimate value;
    we never assume a missing reading equals zero, and we never replace real
    zeros with the median. Only genuinely missing (NaN) values are imputed.
    """
    df = df.copy()
    n_rows = len(df)
    total_filled = 0

    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
    categorical_cols = [c for c in df.columns if c not in numeric_cols]

    for col in numeric_cols:
        missing = df[col].isna().sum()
        if missing == 0:
            continue
        median_value = df[col].median()
        df[col] = df[col].fillna(median_value)
        total_filled += missing
        logger.info(
            f"  Column '{col}': filled {missing} missing values "
            f"with median ({median_value:.3f})."
        )

    for col in categorical_cols:
        missing = df[col].isna().sum()
        if missing == 0:
            continue
        if df[col].dropna().empty:
            continue
        mode_value = df[col].mode(dropna=True)
        if len(mode_value) == 0:
            continue
        mode_value = mode_value.iloc[0]
        df[col] = df[col].fillna(mode_value)
        total_filled += missing
        logger.info(
            f"  Column '{col}': filled {missing} missing values "
            f"with mode ('{mode_value}')."
        )

    if total_filled == 0:
        logger.info("  No missing values found - no imputation required.")
    else:
        logger.info(f"  Total values imputed: {total_filled} ({n_rows} rows total).")

    return df


def remove_duplicate_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Remove exact duplicate rows and report how many were removed."""
    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    removed = before - len(df)
    if removed > 0:
        logger.info(f"  Removed {removed} exact duplicate rows ({removed / before * 100:.2f}%).")
    else:
        logger.info("  No exact duplicate rows found.")
    return df


# ---------------------------------------------------------------------------
# OUTLIER DETECTION (IQR + Z-SCORE) - detect & report, do not force-delete
# ---------------------------------------------------------------------------
def detect_outliers(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    """
    Detect outliers for each numeric column in `columns` using both the IQR
    method and the Z-score method, then report agreement between the two.

    Outliers are NOT removed automatically: in a smart-building energy
    dataset, an unusually high reading may represent a real event (e.g. an
    HVAC surge, a special occupancy event) rather than a data error. The
    anomaly-detection module (Isolation Forest) is used later for a more
    holistic, multivariate view; this function purely reports univariate
    statistical outliers for transparency.
    """
    records = []
    for col in columns:
        if col not in df.columns:
            continue
        series = df[col].dropna()
        if series.empty or series.nunique() <= 1:
            continue

        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - config.OUTLIER_IQR_MULTIPLIER * iqr
        upper = q3 + config.OUTLIER_IQR_MULTIPLIER * iqr
        iqr_outliers = int(((series < lower) | (series > upper)).sum())

        mean, std = series.mean(), series.std()
        if std == 0 or np.isnan(std):
            z_outliers = 0
        else:
            z_scores = (series - mean) / std
            z_outliers = int((z_scores.abs() > config.OUTLIER_Z_THRESHOLD).sum())

        records.append(
            {
                "column": col,
                "iqr_lower_bound": round(lower, 3),
                "iqr_upper_bound": round(upper, 3),
                "iqr_outlier_count": iqr_outliers,
                "iqr_outlier_percent": round(iqr_outliers / len(series) * 100, 2),
                "zscore_outlier_count": z_outliers,
                "zscore_outlier_percent": round(z_outliers / len(series) * 100, 2),
                "decision": (
                    "Retained - flagged for review "
                    "(unusual values may be genuine building events)"
                ),
            }
        )

    outlier_df = pd.DataFrame(records)
    if not outlier_df.empty:
        logger.info("\nOutlier Detection Summary (IQR vs Z-score)")
        logger.info("-" * 50)
        for _, row in outlier_df.iterrows():
            logger.info(
                f"  {row['column']:<25} IQR: {row['iqr_outlier_count']:>4} "
                f"({row['iqr_outlier_percent']}%)   "
                f"Z-score: {row['zscore_outlier_count']:>4} "
                f"({row['zscore_outlier_percent']}%)"
            )
        logger.info(
            "  Decision: outliers are RETAINED in the dataset. They are "
            "visualized and revisited during anomaly detection rather than "
            "deleted, since abnormal energy readings can be meaningful."
        )
        logger.info("-" * 50)
    return outlier_df


def clean_pipeline(df: pd.DataFrame, detected_columns: dict) -> dict:
    """
    Run the full cleaning pipeline and return a dictionary with the cleaned
    dataframe plus a summary of every action taken (used later by the
    report generator so that the report never has to invent numbers).
    """
    summary = {}
    logger.info("\nCleaning dataset...")

    ts_col = detected_columns.get("timestamp")
    df, invalid_ts = parse_and_sort_timestamp(df, ts_col)
    summary["invalid_timestamps_removed"] = invalid_ts

    before_dupes = len(df)
    df = remove_duplicate_rows(df)
    summary["duplicate_rows_removed"] = before_dupes - len(df)

    df = handle_missing_values(df, detected_columns)

    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
    outlier_df = detect_outliers(df, numeric_cols)
    outlier_path = os.path.join(config.TABLES_DIR, "outlier_report.csv")
    outlier_df.to_csv(outlier_path, index=False)
    logger.info(f"  Outlier report saved -> {outlier_path}")

    summary["outlier_report"] = outlier_df
    summary["cleaned_df"] = df
    summary["final_rows"] = len(df)
    return summary
