"""Generates batch-prediction CSV templates from the actual processed
feature schema for each scenario, for use in the Batch Prediction dashboard
page and manual API testing."""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_PROCESSED_DIR, DATA_SAMPLES_DIR, RANDOM_SEED, SCENARIO_EARLY, SCENARIO_LATER
from src.preprocessing import get_raw_input_columns
from src.utils import get_logger

logger = get_logger(__name__)


def main() -> None:
    DATA_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    for scenario in (SCENARIO_EARLY, SCENARIO_LATER):
        raw_columns = get_raw_input_columns(scenario)
        test_frame = pd.read_csv(DATA_PROCESSED_DIR / f"{scenario}_test.csv")
        sample = test_frame[raw_columns].sample(5, random_state=RANDOM_SEED).reset_index(drop=True)
        path = DATA_SAMPLES_DIR / f"{scenario}_batch_template.csv"
        sample.to_csv(path, index=False)
        logger.info("Saved sample template for '%s' to %s", scenario, path)


if __name__ == "__main__":
    main()
