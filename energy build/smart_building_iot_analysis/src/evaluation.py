"""
evaluation.py
=============
Evaluates every trained regression model on the held-out test set using
MAE, RMSE, R^2 and MAPE (MAPE is skipped/flagged when the actual values
contain zeros or near-zero values, since it becomes mathematically
unstable / misleading in that case).

The "best" model is never hardcoded - it is selected dynamically according
to the configured primary metric (RMSE by default, lower is better).
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from config import config
from src.utils import setup_logging

logger = setup_logging()


def _safe_mape(y_true, y_pred) -> float:
    """Mean Absolute Percentage Error, guarded against division by zero."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mask = np.abs(y_true) > 1e-6  # ignore near-zero actuals to avoid explosion
    if mask.sum() == 0:
        return np.nan
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100)


def evaluate_models(trained_models: dict, X_test, y_test) -> pd.DataFrame:
    """Compute evaluation metrics for every trained model."""
    records = []
    predictions = {}

    zero_or_near_zero = bool((np.abs(y_test) < 1e-6).any())

    for name, model in trained_models.items():
        y_pred = model.predict(X_test)
        predictions[name] = y_pred

        mae = mean_absolute_error(y_test, y_pred)
        rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
        r2 = r2_score(y_test, y_pred)
        mape = _safe_mape(y_test, y_pred) if not zero_or_near_zero else np.nan

        records.append(
            {
                "model": name,
                "MAE": round(mae, 4),
                "RMSE": round(rmse, 4),
                "R2": round(r2, 4),
                "MAPE_percent": round(mape, 2) if not np.isnan(mape) else "N/A (near-zero actuals present)",
            }
        )

    results_df = pd.DataFrame(records).sort_values(by=config.PRIMARY_METRIC, ascending=True)
    out_path = os.path.join(config.TABLES_DIR, "model_comparison.csv")
    results_df.to_csv(out_path, index=False)

    logger.info("\nModel Evaluation Results (sorted by " + config.PRIMARY_METRIC + ")")
    logger.info("-" * 70)
    for _, row in results_df.iterrows():
        logger.info(
            f"  {row['model']:<20} MAE={row['MAE']:<10} RMSE={row['RMSE']:<10} "
            f"R2={row['R2']:<8} MAPE={row['MAPE_percent']}"
        )
    logger.info(f"  Model comparison table saved -> {out_path}")
    logger.info("-" * 70)

    best_model_name = results_df.iloc[0]["model"]
    logger.info(
        f"  Best model based on {config.PRIMARY_METRIC}: '{best_model_name}' "
        f"(calculated from actual test-set predictions above)."
    )

    _plot_model_comparison(results_df)
    _plot_actual_vs_predicted(y_test, predictions, best_model_name)

    return results_df, predictions, best_model_name


def _plot_model_comparison(results_df: pd.DataFrame):
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    metrics = ["MAE", "RMSE", "R2"]
    colors = ["#4C72B0", "#DD8452", "#55A868"]
    for ax, metric, color in zip(axes, metrics, colors):
        ax.bar(results_df["model"], results_df[metric], color=color)
        ax.set_title(metric)
        ax.tick_params(axis="x", rotation=30)
    fig.suptitle("Model Comparison - MAE, RMSE, R2 (calculated on test set)")
    path = os.path.join(config.FIGURES_DIR, "model_comparison.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  Saved figure -> {path}")


def _plot_actual_vs_predicted(y_test, predictions: dict, best_model_name: str):
    y_pred = predictions[best_model_name]
    fig, ax = plt.subplots(figsize=(6.5, 6))
    ax.scatter(y_test, y_pred, alpha=0.4, s=18, color="#4C72B0")
    lims = [min(y_test.min(), y_pred.min()), max(y_test.max(), y_pred.max())]
    ax.plot(lims, lims, color="red", linewidth=1.5, linestyle="--", label="Perfect prediction")
    ax.set_xlabel("Actual Energy Consumption")
    ax.set_ylabel("Predicted Energy Consumption")
    ax.set_title(f"Actual vs Predicted Energy Consumption - {best_model_name}")
    ax.legend()
    path = os.path.join(config.FIGURES_DIR, "actual_vs_predicted_best_model.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  Saved figure -> {path}")
