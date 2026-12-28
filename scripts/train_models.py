"""Trains and selects the best model for each prediction scenario."""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_PROCESSED_DIR, SCENARIO_EARLY, SCENARIO_LATER
from src.database import init_database, register_model_version
from src.train import save_best_model, train_scenario_models
from src.utils import get_logger

logger = get_logger(__name__)


def main() -> None:
    init_database()
    for scenario in (SCENARIO_EARLY, SCENARIO_LATER):
        train_frame = pd.read_csv(DATA_PROCESSED_DIR / f"{scenario}_train.csv")
        logger.info("Training models for scenario '%s' (%d training rows)", scenario, len(train_frame))

        results = train_scenario_models(train_frame, scenario)
        selection = save_best_model(results, scenario)

        register_model_version(
            scenario=scenario,
            model_name=selection["best_name"],
            version_tag="v1.0.0",
            cv_pr_auc=selection["summary"]["candidates"][selection["best_name"]]["cv_pr_auc"],
        )


if __name__ == "__main__":
    main()
