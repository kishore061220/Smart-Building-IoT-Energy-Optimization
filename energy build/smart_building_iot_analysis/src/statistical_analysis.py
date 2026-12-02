"""
statistical_analysis.py
========================
Research-level statistical analysis between the energy column and every
other numeric IoT parameter:

- Pearson correlation  (linear relationships)
- Spearman correlation (monotonic relationships, robust to non-normality)
- p-values and significance flags

IMPORTANT: correlation does NOT imply causation. This module only reports
statistical association; no causal claims are made anywhere in this
project.
"""

import os

import numpy as np
import pandas as pd
from scipy import stats

from config import config
from src.utils import setup_logging

logger = setup_logging()

SIGNIFICANCE_ALPHA = 0.05


def correlation_analysis(df: pd.DataFrame, target_col: str) -> pd.DataFrame:
    """
    Compute Pearson and Spearman correlation (with p-values) between
    `target_col` and every other numeric column.
    """
    if target_col is None or target_col not in df.columns:
        logger.info(
            "\nSkipping statistical correlation analysis - "
            "no energy/target column was detected in the dataset."
        )
        return pd.DataFrame()

    numeric_df = df.select_dtypes(include=np.number)
    feature_cols = [c for c in numeric_df.columns if c != target_col]

    records = []
    for col in feature_cols:
        pair = df[[target_col, col]].dropna()
        if len(pair) < 3 or pair[col].nunique() <= 1:
            continue

        pearson_r, pearson_p = stats.pearsonr(pair[target_col], pair[col])
        spearman_r, spearman_p = stats.spearmanr(pair[target_col], pair[col])

        records.append(
            {
                "feature": col,
                "pearson_correlation": round(pearson_r, 4),
                "pearson_p_value": round(pearson_p, 6),
                "pearson_significant_at_0.05": pearson_p < SIGNIFICANCE_ALPHA,
                "spearman_correlation": round(spearman_r, 4),
                "spearman_p_value": round(spearman_p, 6),
                "spearman_significant_at_0.05": spearman_p < SIGNIFICANCE_ALPHA,
                "sample_size": len(pair),
            }
        )

    result_df = pd.DataFrame(records).sort_values(
        by="pearson_correlation", key=lambda s: s.abs(), ascending=False
    )

    out_path = os.path.join(config.TABLES_DIR, "correlation_analysis.csv")
    result_df.to_csv(out_path, index=False)

    logger.info("\nStatistical Correlation Analysis (Target: Energy Consumption)")
    logger.info("-" * 70)
    for _, row in result_df.iterrows():
        sig = "significant" if row["pearson_significant_at_0.05"] else "not significant"
        logger.info(
            f"  {row['feature']:<25} Pearson r = {row['pearson_correlation']:>7} "
            f"(p={row['pearson_p_value']:.4f}, {sig})"
        )
    logger.info("  NOTE: Correlation measures statistical association only.")
    logger.info("  It does NOT prove that one variable causes changes in another.")
    logger.info(f"  Correlation table saved -> {out_path}")
    logger.info("-" * 70)

    return result_df
