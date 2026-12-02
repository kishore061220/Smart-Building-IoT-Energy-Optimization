"""
data_loader.py
==============
Locates and loads the IoT smart-building dataset from `data/raw/`.

Supported formats: .csv, .xlsx, .xls

If more than one dataset file is found, the loader scores every candidate
file by how many important semantic columns (energy, timestamp,
temperature, humidity, ...) it detects and picks the best one.

If NO dataset is found at all, a clearly-labelled synthetic demonstration
dataset is generated so that the pipeline remains runnable end-to-end for
testing/demo purposes. This is only a fallback - the project is designed
to be used with a real IoT dataset placed in `data/raw/`.
"""

import glob
import os

import numpy as np
import pandas as pd

from config import config
from src.utils import detect_columns, setup_logging

logger = setup_logging()

SUPPORTED_EXTENSIONS = (".csv", ".xlsx", ".xls")


def _read_any(file_path: str) -> pd.DataFrame:
    """Read a csv/xlsx/xls file into a DataFrame."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".csv":
        return pd.read_csv(file_path)
    if ext in (".xlsx", ".xls"):
        return pd.read_excel(file_path)
    raise ValueError(f"Unsupported file extension: {ext}")


def _score_dataset(df: pd.DataFrame) -> int:
    """Score a dataframe by how many semantic columns can be detected."""
    detected = detect_columns(df.columns)
    return sum(1 for v in detected.values() if v is not None)


def find_dataset_files(raw_dir: str) -> list:
    """Return every supported dataset file inside `raw_dir`."""
    files = []
    for ext in SUPPORTED_EXTENSIONS:
        files.extend(glob.glob(os.path.join(raw_dir, f"*{ext}")))
    # ignore temporary Excel lock files such as ~$file.xlsx
    files = [f for f in files if not os.path.basename(f).startswith("~$")]
    return sorted(files)


def generate_synthetic_dataset(n_rows: int = 4320) -> pd.DataFrame:
    """
    Generate a clearly-labelled SYNTHETIC smart-building IoT dataset.

    This is used ONLY when `data/raw/` is empty, so that a beginner can run
    `python main.py` immediately and see the full pipeline working before
    dropping in their real dataset. The relationships below are built with
    plausible physical logic (energy rises with occupancy, temperature and
    HVAC use) so that the demonstration is meaningful, but they are NOT
    real measurements.
    """
    rng = np.random.default_rng(config.RANDOM_SEED)
    timestamps = pd.date_range("2024-01-01", periods=n_rows, freq="h")

    hour = timestamps.hour
    dow = timestamps.dayofweek
    is_weekend = (dow >= 5).astype(int)
    is_working_hour = ((hour >= 8) & (hour <= 19) & (is_weekend == 0)).astype(int)

    occupancy = np.clip(
        (is_working_hour * rng.normal(25, 6, n_rows))
        + (1 - is_working_hour) * rng.normal(2, 1.5, n_rows),
        0,
        None,
    ).round().astype(int)

    outdoor_cycle = -np.cos(2 * np.pi * hour / 24)
    temperature = 24 + 4 * outdoor_cycle + rng.normal(0, 0.8, n_rows)
    humidity = np.clip(50 - 5 * outdoor_cycle + rng.normal(0, 4, n_rows), 20, 90)
    co2 = 400 + occupancy * 12 + rng.normal(0, 25, n_rows)
    light = np.clip(is_working_hour * rng.normal(400, 60, n_rows), 0, None)
    hvac_status = (np.abs(temperature - 23) > 2).astype(int)

    base_load = 3.0
    energy = (
        base_load
        + 0.05 * occupancy
        + 0.9 * hvac_status * (1 + 0.08 * np.abs(temperature - 23))
        + 0.002 * light
        + rng.normal(0, 0.4, n_rows)
    )
    # inject a handful of realistic anomalies (equipment fault / special event)
    anomaly_idx = rng.choice(n_rows, size=max(5, n_rows // 200), replace=False)
    energy[anomaly_idx] *= rng.uniform(2.0, 3.5, len(anomaly_idx))

    zones = rng.choice(["Zone-A", "Zone-B", "Zone-C"], size=n_rows)

    df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "energy_consumption_kwh": energy.round(3),
            "temperature_c": temperature.round(2),
            "humidity_percent": humidity.round(2),
            "co2_ppm": co2.round(1),
            "occupancy_count": occupancy,
            "light_intensity_lux": light.round(1),
            "hvac_status": hvac_status,
            "zone": zones,
        }
    )
    return df


def load_dataset() -> tuple:
    """
    Main entry point used by main.py / the notebook / the dashboard.

    Returns
    -------
    df : pd.DataFrame               the raw loaded dataset
    detected_columns : dict         semantic-name -> real column name
    source_description : str        human readable description of the source
    """
    candidates = find_dataset_files(config.RAW_DATA_DIR)

    if not candidates:
        logger.info(
            f"No dataset file found in '{config.RAW_DATA_DIR}'. "
            "Generating a clearly-labelled SYNTHETIC demonstration dataset "
            "so the pipeline can run end-to-end. "
            "Place your real IoT dataset (.csv/.xlsx/.xls) inside "
            "'data/raw/' and re-run to analyze real data."
        )
        df = generate_synthetic_dataset()
        source_description = "SYNTHETIC demonstration dataset (auto-generated, no real file found)"
    elif len(candidates) == 1:
        source_description = os.path.basename(candidates[0])
        logger.info(f"Found one dataset file: {source_description}")
        df = _read_any(candidates[0])
    else:
        logger.info(f"Found {len(candidates)} dataset files in data/raw/:")
        for f in candidates:
            logger.info(f"   - {os.path.basename(f)}")
        scored = []
        for f in candidates:
            try:
                tmp_df = _read_any(f)
                scored.append((_score_dataset(tmp_df), f, tmp_df))
            except Exception as exc:  # noqa: BLE001
                logger.info(f"   Could not read {os.path.basename(f)}: {exc}")
        if not scored:
            raise FileNotFoundError(
                "Multiple files were found in data/raw/ but none could be read."
            )
        scored.sort(key=lambda x: x[0], reverse=True)
        best_score, best_file, df = scored[0]
        source_description = os.path.basename(best_file)
        logger.info(
            f"Selected '{source_description}' automatically "
            f"(matched {best_score} known IoT parameters)."
        )

    if df.empty:
        raise ValueError("The loaded dataset is empty. Please provide a valid dataset.")

    detected_columns = detect_columns(df.columns)
    return df, detected_columns, source_description
