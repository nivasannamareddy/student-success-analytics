"""Runs the full data pipeline: ingest raw CSVs, validate quality, combine
with leakage-safe student grouping, split, and persist processed CSVs for
both prediction scenarios."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_PROCESSED_DIR, METRICS_DIR, SCENARIO_EARLY, SCENARIO_LATER
from src.data_ingestion import load_math_and_portuguese
from src.data_validation import run_data_quality_report
from src.preprocessing import build_combined_dataset, build_feature_target_frame, split_data
from src.utils import get_logger

logger = get_logger(__name__)


def main() -> None:
    math_df, por_df = load_math_and_portuguese()

    math_report = run_data_quality_report(math_df, "math")
    por_report = run_data_quality_report(por_df, "portuguese")

    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    (METRICS_DIR / "data_quality_report.json").write_text(
        json.dumps({"math": math_report.to_dict(), "portuguese": por_report.to_dict()}, indent=2)
    )

    if not math_report.is_valid or not por_report.is_valid:
        raise RuntimeError("Raw dataset failed schema validation. See data_quality_report.json")

    combined = build_combined_dataset(math_df, por_df)

    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    combined.to_csv(DATA_PROCESSED_DIR / "combined_students.csv", index=False)
    logger.info("Saved combined processed dataset: %s rows", len(combined))

    for scenario in (SCENARIO_EARLY, SCENARIO_LATER):
        frame = build_feature_target_frame(combined, scenario)
        train_frame, test_frame = split_data(frame)
        train_frame.to_csv(DATA_PROCESSED_DIR / f"{scenario}_train.csv", index=False)
        test_frame.to_csv(DATA_PROCESSED_DIR / f"{scenario}_test.csv", index=False)
        logger.info(
            "Scenario '%s' saved: train=%d rows, test=%d rows", scenario, len(train_frame), len(test_frame)
        )


if __name__ == "__main__":
    main()
