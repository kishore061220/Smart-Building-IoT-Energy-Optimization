"""
model_training.py
==================
Builds and trains multiple regression models to predict energy consumption:
    1. Linear Regression
    2. Random Forest Regressor
    3. Gradient Boosting Regressor
    4. XGBoost Regressor (optional - falls back gracefully if not installed)

TRAIN / TEST SPLIT STRATEGY
----------------------------
If a timestamp column is available, we use a CHRONOLOGICAL split
(first 80% of time = train, last 20% = test). This is the scientifically
correct approach for time-dependent energy data because:
- It mimics the real deployment scenario: the model is trained on the past
  and evaluated on the (relative) future.
- A random split would let the model "peek" at data points that are
  temporally close to (or even interleaved with) test rows, which is a
  form of data leakage and produces overly optimistic metrics.

If no timestamp is available, a random split (fixed random_state) is used
because there is no temporal ordering to respect.
"""

import os

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

from config import config
from src.utils import setup_logging

logger = setup_logging()

try:
    from xgboost import XGBRegressor

    XGBOOST_AVAILABLE = True
except Exception:  # noqa: BLE001
    XGBOOST_AVAILABLE = False


def build_feature_matrix(df: pd.DataFrame, detected_columns: dict, engineered_cols: list):
    """
    Assemble the feature matrix X and target vector y for energy prediction.

    Only numeric, non-target, non-identifier columns are used as features,
    which automatically adapts to whatever the dataset actually contains.
    """
    target_col = detected_columns.get("energy")
    if target_col is None or target_col not in df.columns:
        return None, None, None, "No energy/power column detected - cannot build a prediction target."

    exclude = {target_col, "anomaly_label", "anomaly_score"}
    ts_col = detected_columns.get("timestamp")
    if ts_col:
        exclude.add(ts_col)

    numeric_df = df.select_dtypes(include=np.number)
    feature_cols = [c for c in numeric_df.columns if c not in exclude]
    feature_cols = [c for c in feature_cols if numeric_df[c].nunique(dropna=True) > 1]

    if len(feature_cols) == 0:
        return None, None, None, "No usable numeric feature columns were found besides the target."

    model_df = df[feature_cols + [target_col]].dropna()
    if len(model_df) < 30:
        return None, None, None, (
            f"Only {len(model_df)} complete rows available after dropping missing "
            "values - insufficient samples to train a reliable model (need >= 30)."
        )

    X = model_df[feature_cols]
    y = model_df[target_col]
    return X, y, feature_cols, None


def chronological_or_random_split(X, y, df, detected_columns):
    """Split data chronologically if a timestamp exists, else randomly."""
    ts_col = detected_columns.get("timestamp")
    if ts_col and ts_col in df.columns:
        # X, y are already row-aligned with df (same index) after dropna
        ordered_index = df.loc[X.index, ts_col].sort_values().index
        split_point = int(len(ordered_index) * (1 - config.TEST_SIZE))
        train_idx, test_idx = ordered_index[:split_point], ordered_index[split_point:]
        X_train, X_test = X.loc[train_idx], X.loc[test_idx]
        y_train, y_test = y.loc[train_idx], y.loc[test_idx]
        split_method = (
            f"Chronological split (first {int((1 - config.TEST_SIZE) * 100)}% train / "
            f"last {int(config.TEST_SIZE * 100)}% test) - preserves time order to "
            "avoid training on the future and testing on the past."
        )
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_SEED
        )
        split_method = (
            f"Random split ({int((1 - config.TEST_SIZE) * 100)}% train / "
            f"{int(config.TEST_SIZE * 100)}% test, random_state="
            f"{config.RANDOM_SEED}) - no timestamp available to order the data."
        )

    logger.info(f"\nTrain/Test split strategy: {split_method}")
    logger.info(f"  Training samples: {len(X_train)}   Testing samples: {len(X_test)}")
    return X_train, X_test, y_train, y_test, split_method


def get_model_zoo() -> dict:
    """Return the dictionary of models to train. XGBoost is optional."""
    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=300, random_state=config.RANDOM_SEED, n_jobs=-1
        ),
        "Gradient Boosting": GradientBoostingRegressor(random_state=config.RANDOM_SEED),
    }
    if XGBOOST_AVAILABLE:
        models["XGBoost"] = XGBRegressor(
            n_estimators=300,
            random_state=config.RANDOM_SEED,
            objective="reg:squarederror",
            verbosity=0,
        )
    else:
        logger.info(
            "\nNOTE: XGBoost is not installed/available - continuing with "
            "scikit-learn models only (Linear Regression, Random Forest, "
            "Gradient Boosting). Install 'xgboost' to include it."
        )
    return models


def train_models(X_train, y_train) -> dict:
    """Fit every model in the zoo and return a dict of {name: fitted_model}."""
    models = get_model_zoo()
    trained = {}
    logger.info("\nTraining models...")
    for name, model in models.items():
        try:
            model.fit(X_train, y_train)
            trained[name] = model
            logger.info(f"  {name:<20} trained successfully.")
        except Exception as exc:  # noqa: BLE001
            logger.info(f"  {name:<20} FAILED to train ({exc}) - skipping this model.")
    return trained


def save_models(trained_models: dict, feature_cols: list):
    """Persist trained models to outputs/models/ using joblib."""
    for name, model in trained_models.items():
        safe_name = name.lower().replace(" ", "_")
        path = os.path.join(config.MODELS_DIR, f"{safe_name}.joblib")
        joblib.dump({"model": model, "feature_columns": feature_cols}, path)
    logger.info(f"  Saved {len(trained_models)} trained model(s) -> {config.MODELS_DIR}")
