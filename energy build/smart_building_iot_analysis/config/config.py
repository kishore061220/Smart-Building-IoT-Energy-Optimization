"""
config.py
=========
Central configuration for the Smart Building IoT Analysis project.

Keeping every path, constant and threshold in a single file makes the
project easy to understand and modify without touching the analysis
logic in `src/`.
"""

import os

# ---------------------------------------------------------------------------
# BASE PATHS (all paths are relative to the project root -> no hardcoded
# absolute Windows paths, so the project works on any machine / any user)
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")

OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
FIGURES_DIR = os.path.join(OUTPUT_DIR, "figures")
MODELS_DIR = os.path.join(OUTPUT_DIR, "models")
TABLES_DIR = os.path.join(OUTPUT_DIR, "tables")
REPORTS_DIR = os.path.join(OUTPUT_DIR, "reports")

ALL_OUTPUT_DIRS = [FIGURES_DIR, MODELS_DIR, TABLES_DIR, REPORTS_DIR]
ALL_DATA_DIRS = [RAW_DATA_DIR, PROCESSED_DATA_DIR]

# ---------------------------------------------------------------------------
# REPRODUCIBILITY
# ---------------------------------------------------------------------------
RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# TRAIN / TEST SPLIT
# ---------------------------------------------------------------------------
TEST_SIZE = 0.2  # last 20% (chronological) or random 20% if no timestamp

# ---------------------------------------------------------------------------
# DATA QUALITY / CLEANING THRESHOLDS
# ---------------------------------------------------------------------------
CONSTANT_COLUMN_THRESHOLD = 1          # a column with <= 1 unique value is constant
OUTLIER_IQR_MULTIPLIER = 1.5
OUTLIER_Z_THRESHOLD = 3.0

# ---------------------------------------------------------------------------
# ANOMALY DETECTION
# ---------------------------------------------------------------------------
ISOLATION_FOREST_CONTAMINATION = "auto"

# ---------------------------------------------------------------------------
# MODEL SELECTION CRITERION
# ---------------------------------------------------------------------------
PRIMARY_METRIC = "RMSE"          # lower is better
SECONDARY_METRICS = ["MAE", "R2"]

# ---------------------------------------------------------------------------
# COLUMN DETECTION KEYWORDS
# ---------------------------------------------------------------------------
# The real-world dataset supplied by the user may use very different column
# names (e.g. "Energy Consumption", "electricity_kwh", "Power_Consumption").
# Instead of hardcoding one exact name, we search for these keywords
# (case-insensitive, punctuation-insensitive) inside every column name and
# pick the best match. This makes the pipeline robust to naming differences.
COLUMN_KEYWORDS = {
    "timestamp": [
        "timestamp", "date_time", "datetime", "date", "time", "recorded_at",
        "reading_time",
    ],
    "energy": [
        "energy_consumption", "energyconsumption", "energy", "electricity",
        "power_consumption", "powerconsumption", "power", "kwh", "kw",
        "load", "consumption",
    ],
    "temperature": [
        "temperature", "temp", "room_temp", "indoor_temp", "ambient_temp",
    ],
    "humidity": [
        "humidity", "relative_humidity", "rh",
    ],
    "co2": [
        "co2", "carbon_dioxide", "co2_level", "air_quality",
    ],
    "occupancy": [
        "occupancy", "occupant", "people_count", "occupied", "presence",
    ],
    "light": [
        "light", "lighting", "illuminance", "lux",
    ],
    "hvac": [
        "hvac", "ac_status", "air_conditioning", "cooling", "heating",
    ],
    "zone": [
        "zone", "room", "location", "building", "floor",
    ],
}

# Columns that should NEVER be median-imputed with a generic strategy because
# zero can be a legitimate, meaningful reading (e.g. zero occupancy at night,
# zero energy during shutdown). These are handled with extra care in
# data_cleaning.py instead of a blind fill.
ZERO_MEANINGFUL_KEYWORDS = ["occupancy", "energy", "power", "light"]
