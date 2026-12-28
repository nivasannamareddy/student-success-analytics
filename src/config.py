"""Central configuration for paths, random seeds, and modeling constants."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DATA_SAMPLES_DIR = PROJECT_ROOT / "data" / "samples"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
METRICS_DIR = REPORTS_DIR / "metrics"
DB_PATH = PROJECT_ROOT / "data" / "processed" / "app_data.sqlite"

UCI_DATASET_URL = "https://archive.ics.uci.edu/static/public/320/student+performance.zip"

RANDOM_SEED = 42

MATH_RAW_FILE = DATA_RAW_DIR / "student-mat.csv"
PORTUGUESE_RAW_FILE = DATA_RAW_DIR / "student-por.csv"

# Final grades (G1, G2, G3) are on a 0-20 scale. A student is labeled
# "at risk of academic underperformance" when the final grade (G3) falls
# below this threshold. This mirrors the threshold used in the source
# UCI documentation distinguishing pass (>=10) from fail (<10) on the
# Portuguese 20-point scale, and is documented in DATA_DICTIONARY.md.
RISK_GRADE_THRESHOLD = 10

# Columns shared across the math and Portuguese tables that identify the
# same student when both subjects were taken, used to de-duplicate overlap
# between the two datasets per the original dataset documentation.
STUDENT_MATCH_KEYS = [
    "school", "sex", "age", "address", "famsize", "Pstatus",
    "Medu", "Fedu", "Mjob", "Fjob", "reason", "nursery", "internet",
]

GRADE_COLUMNS = ["G1", "G2", "G3"]

TARGET_COLUMN = "at_risk"

SCENARIO_EARLY = "early_stage"  # no G1, G2, G3
SCENARIO_LATER = "later_stage"  # G1, G2 included, G3 excluded

TEST_SIZE = 0.2
VALIDATION_SIZE = 0.2  # fraction of the remaining training data

CATEGORICAL_FEATURES = [
    "school", "sex", "address", "famsize", "Pstatus", "Mjob", "Fjob",
    "reason", "guardian", "schoolsup", "famsup", "paid", "activities",
    "nursery", "higher", "internet", "romantic", "subject",
]

NUMERICAL_FEATURES = [
    "age", "Medu", "Fedu", "traveltime", "studytime", "failures",
    "famrel", "freetime", "goout", "Dalc", "Walc", "health", "absences",
]

SENSITIVE_ATTRIBUTES = ["sex", "address", "Pstatus", "famsize"]
