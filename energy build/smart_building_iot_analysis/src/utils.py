"""
utils.py
========
Small, shared helper functions used across the whole project:
- logging setup
- folder creation
- robust column detection (handles differing column names automatically)
"""

import logging
import os
import re
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config


def setup_logging(name: str = "smart_building") -> logging.Logger:
    """Create a simple, readable console logger used by every module."""
    logger = logging.getLogger(name)
    if logger.handlers:  # avoid duplicate handlers if called multiple times
        return logger

    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter("%(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def ensure_directories(paths) -> None:
    """Create every directory in `paths` if it does not already exist."""
    for path in paths:
        os.makedirs(path, exist_ok=True)


def _normalize(text: str) -> str:
    """Lower-case a string and strip non-alphanumeric characters."""
    return re.sub(r"[^a-z0-9]", "", str(text).lower())


def detect_columns(columns) -> dict:
    """
    Compare the real column names of the dataset against a dictionary of
    keywords (config.COLUMN_KEYWORDS) and return the best matching real
    column name for every semantic concept (energy, temperature, ...).

    This is the "robust dataset-detection layer" required so that the
    pipeline keeps working even when column names differ from dataset to
    dataset (e.g. "Energy Consumption (kWh)" vs "power" vs "electricity").

    Returns
    -------
    dict: {semantic_name: actual_column_name_or_None}
    """
    normalized_lookup = {col: _normalize(col) for col in columns}
    detected = {}

    for semantic_name, keywords in config.COLUMN_KEYWORDS.items():
        match = None
        best_score = 0
        for col, norm_col in normalized_lookup.items():
            for kw in keywords:
                norm_kw = _normalize(kw)
                if norm_kw and norm_kw in norm_col:
                    # Prefer the longest keyword match (more specific)
                    score = len(norm_kw)
                    if score > best_score:
                        best_score = score
                        match = col
        detected[semantic_name] = match

    return detected


def print_detection_summary(detected: dict, logger=None) -> None:
    """Print a clear, human-readable summary of what was auto-detected."""
    log = logger.info if logger else print
    log("\nColumn Detection Summary")
    log("-" * 50)
    for semantic_name, column in detected.items():
        status = column if column else "NOT FOUND"
        log(f"  {semantic_name:<12} -> {status}")
    log("-" * 50)

    if detected.get("energy") is None:
        log(
            "WARNING: No energy/power/electricity related column could be "
            "detected automatically. Predictive modeling for energy "
            "consumption will not be possible until such a column exists "
            "in the dataset."
        )
    if detected.get("timestamp") is None:
        log(
            "NOTE: No timestamp/date/time column detected. Time-based "
            "analysis and chronological train/test splitting will be "
            "skipped; a random split will be used instead."
        )
