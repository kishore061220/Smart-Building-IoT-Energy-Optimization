"""
explainability.py
==================
Feature importance analysis for tree-based models, plus SHAP-based
explainable AI when the `shap` package is available and compatible.

If SHAP fails to import or raises any error while explaining the model,
the failure is caught, logged clearly, and the pipeline continues using
the model's native feature importance as a fallback. The project never
crashes because of an optional explainability library.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config import config
from src.utils import setup_logging

logger = setup_logging()


def feature_importance_analysis(trained_models: dict, feature_cols: list) -> pd.DataFrame:
    """
    Extract feature_importances_ from tree-based models (Random Forest,
    Gradient Boosting, XGBoost) and combine them into a ranked table.
    Linear Regression uses absolute coefficient magnitude instead.
    """
    records = []
    for name, model in trained_models.items():
        if hasattr(model, "feature_importances_"):
            importances = model.feature_importances_
        elif hasattr(model, "coef_"):
            importances = np.abs(model.coef_)
        else:
            continue
        for feat, imp in zip(feature_cols, importances):
            records.append({"model": name, "feature": feat, "importance": float(imp)})

    if not records:
        logger.info("\nNo model exposed usable feature importances.")
        return pd.DataFrame()

    imp_df = pd.DataFrame(records)
    pivot = imp_df.pivot_table(index="feature", columns="model", values="importance").fillna(0)
    pivot["average_importance"] = pivot.mean(axis=1)
    pivot = pivot.sort_values("average_importance", ascending=False).reset_index()

    out_path = os.path.join(config.TABLES_DIR, "feature_importance.csv")
    pivot.to_csv(out_path, index=False)

    logger.info("\nFeature Importance (averaged across tree-based/linear models)")
    logger.info("-" * 60)
    for _, row in pivot.head(10).iterrows():
        logger.info(f"  {row['feature']:<25} {row['average_importance']:.4f}")
    logger.info(f"  Feature importance table saved -> {out_path}")

    fig, ax = plt.subplots(figsize=(8, max(4, len(pivot) * 0.35)))
    top = pivot.head(15).iloc[::-1]
    ax.barh(top["feature"], top["average_importance"], color="#4C72B0")
    ax.set_title("Feature Importance (Averaged Across Models)")
    ax.set_xlabel("Average Importance")
    path = os.path.join(config.FIGURES_DIR, "feature_importance.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  Saved figure -> {path}")
    logger.info("-" * 60)

    return pivot


def shap_explainability(trained_models: dict, X_train, X_test, feature_cols: list, best_model_name: str) -> bool:
    """
    Attempt SHAP explainability on the best-performing model.
    Returns True if SHAP succeeded, False if it fell back gracefully.
    """
    try:
        import shap  # imported here so the whole project works even if
        # shap is not installed / not compatible with the environment.
    except Exception as exc:  # noqa: BLE001
        logger.info(
            f"\nSHAP is not available ({exc}). Skipping SHAP explainability "
            "and relying on the feature-importance analysis above instead."
        )
        return False

    model = trained_models.get(best_model_name)
    if model is None:
        logger.info("\nSHAP skipped - best model not found among trained models.")
        return False

    try:
        logger.info(f"\nRunning SHAP explainability on best model: {best_model_name}...")
        sample = X_test.sample(min(200, len(X_test)), random_state=config.RANDOM_SEED)

        if hasattr(model, "feature_importances_"):
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(sample)
        else:
            background = X_train.sample(min(100, len(X_train)), random_state=config.RANDOM_SEED)
            explainer = shap.Explainer(model.predict, background)
            shap_values = explainer(sample).values

        fig = plt.figure(figsize=(8, 6))
        shap.summary_plot(shap_values, sample, feature_names=feature_cols, show=False)
        path = os.path.join(config.FIGURES_DIR, "shap_summary_plot.png")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info(f"  Saved figure -> {path}")

        mean_abs_shap = np.abs(shap_values).mean(axis=0)
        shap_importance = (
            pd.DataFrame({"feature": feature_cols, "mean_abs_shap_value": mean_abs_shap})
            .sort_values("mean_abs_shap_value", ascending=False)
        )
        out_path = os.path.join(config.TABLES_DIR, "shap_feature_importance.csv")
        shap_importance.to_csv(out_path, index=False)
        logger.info(f"  SHAP feature importance saved -> {out_path}")
        logger.info("  SHAP explainability completed successfully.")
        return True

    except Exception as exc:  # noqa: BLE001
        logger.info(
            f"  SHAP explainability failed during execution ({exc}). "
            "Continuing with feature-importance results as a fallback. "
            "This does not affect the rest of the pipeline."
        )
        return False
