"""
main.py
=======
Entry point for the Smart Building IoT Energy Analysis project.

Run with:
    python main.py

This script orchestrates the full pipeline: data loading, validation,
cleaning, EDA, statistical analysis, time analysis, feature engineering,
anomaly detection, model training, evaluation, explainability, and
automatic report generation. Every stage is wrapped in error handling so
that a problem in one optional stage (e.g. SHAP) never crashes the whole
run.
"""

import sys
import traceback

from config import config
from src.utils import ensure_directories, print_detection_summary, setup_logging

logger = setup_logging()

BANNER = "=" * 58


def _section(title: str):
    logger.info(f"\n{title}")


def main():
    logger.info(BANNER)
    logger.info(" SMART BUILDING IoT DATA ANALYSIS")
    logger.info(BANNER)

    ensure_directories(config.ALL_DATA_DIRS + config.ALL_OUTPUT_DIRS)

    # ------------------------------------------------------------------
    # [1/10] LOAD DATASET
    # ------------------------------------------------------------------
    logger.info("\n[1/10] Loading dataset...")
    try:
        from src.data_loader import load_dataset

        df, detected_columns, source_description = load_dataset()
    except Exception as exc:  # noqa: BLE001
        logger.info(f"\nFATAL ERROR while loading dataset: {exc}")
        logger.info(
            "Please make sure a valid .csv/.xlsx/.xls file exists in 'data/raw/' "
            "or check the file for corruption."
        )
        sys.exit(1)

    # ------------------------------------------------------------------
    # [2/10] VALIDATE DATASET
    # ------------------------------------------------------------------
    logger.info("\n[2/10] Validating dataset...")
    print_detection_summary(detected_columns, logger)
    if len(df) < 10:
        logger.info(
            "FATAL ERROR: dataset has fewer than 10 rows - not enough data to analyze."
        )
        sys.exit(1)

    # ------------------------------------------------------------------
    # [3/10] DATA QUALITY + CLEANING
    # ------------------------------------------------------------------
    logger.info("\n[3/10] Cleaning data...")
    try:
        from src.data_cleaning import clean_pipeline, generate_data_quality_report

        generate_data_quality_report(df)
        cleaning_summary = clean_pipeline(df, detected_columns)
        df = cleaning_summary["cleaned_df"]
    except Exception as exc:  # noqa: BLE001
        logger.info(f"ERROR during data cleaning: {exc}")
        traceback.print_exc()
        sys.exit(1)

    # save the cleaned/processed dataset for reuse (dashboard, notebook, etc.)
    try:
        import os

        processed_path = os.path.join(config.PROCESSED_DATA_DIR, "cleaned_dataset.csv")
        df.to_csv(processed_path, index=False)
        logger.info(f"  Processed dataset saved -> {processed_path}")
    except Exception as exc:  # noqa: BLE001
        logger.info(f"  Could not save processed dataset: {exc}")

    # ------------------------------------------------------------------
    # [4/10] EDA
    # ------------------------------------------------------------------
    logger.info("\n[4/10] Performing EDA...")
    try:
        from src.eda import run_eda

        run_eda(df, detected_columns)
    except Exception as exc:  # noqa: BLE001
        logger.info(f"  WARNING: EDA step encountered an issue and was partially skipped: {exc}")

    time_results = {"available": False}
    try:
        from src.time_analysis import run_time_analysis

        time_results = run_time_analysis(df, detected_columns)
    except Exception as exc:  # noqa: BLE001
        logger.info(f"  WARNING: time-based analysis skipped due to an error: {exc}")

    # ------------------------------------------------------------------
    # [5/10] STATISTICAL ANALYSIS
    # ------------------------------------------------------------------
    logger.info("\n[5/10] Statistical analysis...")
    correlation_df = None
    try:
        from src.statistical_analysis import correlation_analysis

        correlation_df = correlation_analysis(df, detected_columns.get("energy"))
    except Exception as exc:  # noqa: BLE001
        logger.info(f"  WARNING: statistical analysis skipped due to an error: {exc}")

    # ------------------------------------------------------------------
    # [6/10] FEATURE ENGINEERING
    # ------------------------------------------------------------------
    logger.info("\n[6/10] Feature engineering...")
    try:
        from src.feature_engineering import engineer_features

        df = engineer_features(df, detected_columns)
    except Exception as exc:  # noqa: BLE001
        logger.info(f"  WARNING: feature engineering skipped due to an error: {exc}")

    # ------------------------------------------------------------------
    # [7/10] ANOMALY DETECTION
    # ------------------------------------------------------------------
    logger.info("\n[7/10] Detecting anomalies...")
    anomaly_summary = {"available": False}
    try:
        from src.anomaly_detection import detect_anomalies

        df, anomaly_summary = detect_anomalies(df, detected_columns)
    except Exception as exc:  # noqa: BLE001
        logger.info(f"  WARNING: anomaly detection skipped due to an error: {exc}")

    # ------------------------------------------------------------------
    # [8/10] TRAIN ML MODELS
    # ------------------------------------------------------------------
    logger.info("\n[8/10] Training ML models...")
    trained_models, model_results_df, best_model_name = {}, None, None
    feature_cols, split_method, n_train, n_test = [], "N/A", 0, 0
    feature_importance_df, shap_success = None, False

    try:
        from src.model_training import (
            build_feature_matrix,
            chronological_or_random_split,
            save_models,
            train_models,
        )

        X, y, feature_cols, error_msg = build_feature_matrix(df, detected_columns, [])
        if error_msg:
            logger.info(f"  Cannot train models: {error_msg}")
        else:
            X_train, X_test, y_train, y_test, split_method = chronological_or_random_split(
                X, y, df, detected_columns
            )
            n_train, n_test = len(X_train), len(X_test)
            trained_models = train_models(X_train, y_train)
            if trained_models:
                save_models(trained_models, feature_cols)
    except Exception as exc:  # noqa: BLE001
        logger.info(f"  WARNING: model training encountered an error: {exc}")
        traceback.print_exc()

    # ------------------------------------------------------------------
    # [9/10] EVALUATE MODELS + EXPLAINABILITY
    # ------------------------------------------------------------------
    logger.info("\n[9/10] Evaluating models...")
    if trained_models:
        try:
            from src.evaluation import evaluate_models

            model_results_df, predictions, best_model_name = evaluate_models(
                trained_models, X_test, y_test
            )
        except Exception as exc:  # noqa: BLE001
            logger.info(f"  WARNING: model evaluation encountered an error: {exc}")

        try:
            from src.explainability import feature_importance_analysis, shap_explainability

            feature_importance_df = feature_importance_analysis(trained_models, feature_cols)
            if best_model_name:
                shap_success = shap_explainability(
                    trained_models, X_train, X_test, feature_cols, best_model_name
                )
        except Exception as exc:  # noqa: BLE001
            logger.info(f"  WARNING: explainability step encountered an error: {exc}")
    else:
        logger.info("  Skipped - no models were successfully trained.")

    # ------------------------------------------------------------------
    # [10/10] REPORT GENERATION
    # ------------------------------------------------------------------
    logger.info("\n[10/10] Generating report...")
    try:
        from src.report_generator import generate_report

        context = {
            "df_shape": df.shape,
            "detected_columns": detected_columns,
            "source_description": source_description,
            "cleaning_summary": cleaning_summary,
            "correlation_df": correlation_df,
            "time_results": time_results,
            "anomaly_summary": anomaly_summary,
            "model_results_df": model_results_df,
            "best_model_name": best_model_name,
            "feature_importance_df": feature_importance_df,
            "shap_success": shap_success,
            "split_method": split_method,
            "feature_cols": feature_cols,
            "n_train": n_train,
            "n_test": n_test,
        }
        generate_report(context)
    except Exception as exc:  # noqa: BLE001
        logger.info(f"  WARNING: report generation encountered an error: {exc}")
        traceback.print_exc()

    # ------------------------------------------------------------------
    # FINAL SUMMARY
    # ------------------------------------------------------------------
    logger.info(f"\n{BANNER}")
    logger.info(" PROJECT COMPLETED SUCCESSFULLY")
    logger.info(BANNER)
    logger.info("\nDataset:")
    logger.info(f"Rows: {df.shape[0]}")
    logger.info(f"Columns: {df.shape[1]}")
    logger.info("\nEnergy Feature:")
    logger.info(f"{detected_columns.get('energy') or 'Not detected'}")
    logger.info("\nModels trained:")
    if trained_models:
        for name in trained_models:
            logger.info(name)
    else:
        logger.info("None")
    logger.info("\nAnomalies detected:")
    logger.info(f"{anomaly_summary.get('anomaly_count', 'N/A')}")
    logger.info("\nOutputs saved to:")
    logger.info("outputs/")
    logger.info("\nFinal report:")
    logger.info("outputs/reports/final_analysis_report.md")
    logger.info(BANNER)


if __name__ == "__main__":
    main()
