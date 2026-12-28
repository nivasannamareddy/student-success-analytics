"""Generates SHAP global feature importance plots for each scenario's
selected model."""

import json
import sys
from pathlib import Path

import joblib
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_PROCESSED_DIR, MODELS_DIR, RANDOM_SEED, SCENARIO_EARLY, SCENARIO_LATER
from src.explainability import compute_global_shap_values, save_global_shap_summary_plot
from src.utils import get_logger

logger = get_logger(__name__)


def main() -> None:
    for scenario in (SCENARIO_EARLY, SCENARIO_LATER):
        selection = json.loads((MODELS_DIR / f"{scenario}_model_selection.json").read_text())
        best_model_name = selection["selected_model"]

        pipeline = joblib.load(MODELS_DIR / f"{scenario}_best_model.joblib")
        train_frame = pd.read_csv(DATA_PROCESSED_DIR / f"{scenario}_train.csv")
        sample_df = train_frame.sample(min(150, len(train_frame)), random_state=RANDOM_SEED)

        try:
            shap_values, X_transformed, feature_names = compute_global_shap_values(pipeline, sample_df, scenario)
            save_global_shap_summary_plot(shap_values, X_transformed, feature_names, scenario, best_model_name)
        except Exception as exc:
            logger.error("SHAP explanation failed for scenario '%s': %s", scenario, exc)


if __name__ == "__main__":
    main()
