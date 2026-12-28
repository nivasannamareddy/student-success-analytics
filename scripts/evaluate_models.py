"""Evaluates the selected best model per scenario on the held-out test set,
saves metrics/plots, and runs the fairness audit."""

import json
import sys
from pathlib import Path

import joblib
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_PROCESSED_DIR, METRICS_DIR, MODELS_DIR, SCENARIO_EARLY, SCENARIO_LATER
from src.database import register_model_version
from src.evaluate import compute_test_metrics, save_evaluation_plots, save_metrics_json
from src.fairness import run_fairness_audit
from src.utils import get_logger

logger = get_logger(__name__)


def main() -> None:
    for scenario in (SCENARIO_EARLY, SCENARIO_LATER):
        selection = json.loads((MODELS_DIR / f"{scenario}_model_selection.json").read_text())
        best_model_name = selection["selected_model"]

        pipeline = joblib.load(MODELS_DIR / f"{scenario}_best_model.joblib")
        test_frame = pd.read_csv(DATA_PROCESSED_DIR / f"{scenario}_test.csv")

        metrics, y_test, y_proba, y_pred = compute_test_metrics(pipeline, test_frame, scenario)
        save_metrics_json(metrics, scenario, best_model_name)
        save_evaluation_plots(y_test, y_proba, y_pred, scenario, best_model_name)

        register_model_version(
            scenario=scenario, model_name=best_model_name, version_tag="v1.0.0",
            cv_pr_auc=selection["candidates"][best_model_name]["cv_pr_auc"],
            test_pr_auc=metrics["pr_auc"],
        )

        fairness_audit = run_fairness_audit(test_frame, y_pred, y_proba)
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        (METRICS_DIR / f"{scenario}_fairness_audit.json").write_text(json.dumps(fairness_audit, indent=2))
        logger.info("Saved fairness audit for '%s' to %s", scenario, METRICS_DIR / f"{scenario}_fairness_audit.json")


if __name__ == "__main__":
    main()
