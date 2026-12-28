"""Loads trained pipelines and runs single or batch predictions, shared by
the Streamlit dashboard and the FastAPI service so both surfaces produce
identical results from identical inputs."""

import joblib
import pandas as pd

from src.config import MODELS_DIR
from src.feature_engineering import add_engineered_features
from src.preprocessing import get_feature_columns
from src.utils import get_logger

logger = get_logger(__name__)

_MODEL_CACHE: dict = {}

SUPPORT_PRIORITY_BINS = [
    (0.0, 0.25, "Low"),
    (0.25, 0.5, "Moderate"),
    (0.5, 0.75, "High"),
    (0.75, 1.01, "Critical"),
]


def load_model(scenario: str):
    if scenario not in _MODEL_CACHE:
        model_path = MODELS_DIR / f"{scenario}_best_model.joblib"
        if not model_path.exists():
            raise FileNotFoundError(
                f"No trained model found for scenario '{scenario}' at {model_path}. "
                "Run `python src/train.py` or `make train` first."
            )
        _MODEL_CACHE[scenario] = joblib.load(model_path)
        logger.info("Loaded model for scenario '%s' from %s", scenario, model_path)
    return _MODEL_CACHE[scenario]


def support_priority_label(probability: float) -> str:
    for low, high, label in SUPPORT_PRIORITY_BINS:
        if low <= probability < high:
            return label
    return "Critical"


def suggested_support_options(probability: float, input_row: dict) -> list[str]:
    """Rule-based, human-reviewable suggestions. Not a clinical or
    disciplinary recommendation — framed as options for staff to consider."""
    options = []
    if probability >= 0.5:
        options.append("Schedule a check-in with an academic advisor or counselor")
    if input_row.get("studytime", 2) <= 1:
        options.append("Offer structured study-planning or time-management support")
    if input_row.get("failures", 0) >= 1:
        options.append("Connect with subject-specific tutoring resources")
    if input_row.get("absences", 0) >= 10:
        options.append("Review attendance patterns with the student and family")
    if input_row.get("schoolsup", "no") == "no" and probability >= 0.5:
        options.append("Evaluate eligibility for school-provided educational support")
    if input_row.get("higher", "yes") == "no":
        options.append("Discuss postsecondary and career goals to strengthen engagement")
    if not options:
        options.append("Continue routine academic monitoring; no urgent action indicated")
    return options


def predict_single(scenario: str, input_row: dict) -> dict:
    pipeline = load_model(scenario)
    categorical, numerical = get_feature_columns(scenario)

    row_df = pd.DataFrame([input_row])
    row_df = add_engineered_features(row_df)

    missing = [c for c in categorical + numerical if c not in row_df.columns]
    if missing:
        raise ValueError(f"Missing required input fields: {missing}")

    X = row_df[categorical + numerical]
    probability = float(pipeline.predict_proba(X)[:, 1][0])
    prediction = int(probability >= 0.5)

    return {
        "scenario": scenario,
        "probability_at_risk": probability,
        "predicted_at_risk": prediction,
        "support_priority": support_priority_label(probability),
        "suggested_support_options": suggested_support_options(probability, input_row),
    }


def predict_batch(scenario: str, input_df: pd.DataFrame) -> pd.DataFrame:
    pipeline = load_model(scenario)
    categorical, numerical = get_feature_columns(scenario)

    df = add_engineered_features(input_df.copy())
    missing = [c for c in categorical + numerical if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required input columns: {missing}")

    X = df[categorical + numerical]
    probabilities = pipeline.predict_proba(X)[:, 1]

    result = input_df.copy()
    result["probability_at_risk"] = probabilities
    result["predicted_at_risk"] = (probabilities >= 0.5).astype(int)
    result["support_priority"] = [support_priority_label(p) for p in probabilities]
    return result
