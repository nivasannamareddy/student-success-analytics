"""SHAP-based explainability for the trained pipelines: global feature
importance and individual prediction explanations.

SHAP values quantify each feature's contribution to a specific prediction
relative to the model's average output. They describe statistical
associations the model has learned from historical data; they are not
evidence of a causal relationship between a feature (e.g. "goout") and
academic outcomes.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

from src.config import FIGURES_DIR
from src.preprocessing import get_feature_columns
from src.utils import get_logger

logger = get_logger(__name__)


def _get_transformed_feature_names(preprocessor) -> list[str]:
    return list(preprocessor.get_feature_names_out())


def build_shap_explainer(pipeline, background_df: pd.DataFrame, scenario: str):
    """Builds a SHAP TreeExplainer (or falls back to a model-agnostic
    Explainer) operating on the fitted pipeline's preprocessed feature
    space."""
    categorical, numerical = get_feature_columns(scenario)
    preprocessor = pipeline.named_steps["preprocessor"]
    model = pipeline.named_steps["model"]

    X_background = background_df[categorical + numerical]
    X_transformed = preprocessor.transform(X_background)
    if hasattr(X_transformed, "toarray"):
        X_transformed = X_transformed.toarray()

    feature_names = _get_transformed_feature_names(preprocessor)

    try:
        explainer = shap.TreeExplainer(model)
    except Exception as exc:
        logger.warning("TreeExplainer unavailable (%s); falling back to generic Explainer", exc)
        explainer = shap.Explainer(model.predict_proba, X_transformed)

    return explainer, X_transformed, feature_names


def compute_global_shap_values(pipeline, sample_df: pd.DataFrame, scenario: str):
    explainer, X_transformed, feature_names = build_shap_explainer(pipeline, sample_df, scenario)
    shap_values = explainer.shap_values(X_transformed)

    if isinstance(shap_values, list):
        shap_values = shap_values[1]  # positive class
    elif shap_values.ndim == 3:
        shap_values = shap_values[:, :, 1]

    return shap_values, X_transformed, feature_names


def save_global_shap_summary_plot(shap_values, X_transformed, feature_names, scenario: str, model_name: str) -> str:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(9, 7))
    shap.summary_plot(shap_values, X_transformed, feature_names=feature_names, show=False, max_display=15)
    fig.tight_layout()
    path = FIGURES_DIR / f"{scenario}_{model_name}_shap_summary.png"
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved SHAP summary plot to %s", path)
    return str(path)


def get_global_feature_importance(shap_values, feature_names) -> pd.DataFrame:
    mean_abs_shap = np.abs(shap_values).mean(axis=0)
    importance_df = pd.DataFrame({
        "feature": feature_names,
        "mean_abs_shap_value": mean_abs_shap,
    }).sort_values("mean_abs_shap_value", ascending=False).reset_index(drop=True)
    return importance_df


def explain_single_prediction(pipeline, input_row_df: pd.DataFrame, scenario: str, background_df: pd.DataFrame, top_n: int = 5) -> list[dict]:
    """Returns the top contributing features for one prediction, in
    human-readable form."""
    explainer, _, feature_names = build_shap_explainer(pipeline, background_df, scenario)
    categorical, numerical = get_feature_columns(scenario)
    preprocessor = pipeline.named_steps["preprocessor"]

    X_row = preprocessor.transform(input_row_df[categorical + numerical])
    if hasattr(X_row, "toarray"):
        X_row = X_row.toarray()

    shap_values = explainer.shap_values(X_row)
    if isinstance(shap_values, list):
        shap_values = shap_values[1]
    elif np.ndim(shap_values) == 3:
        shap_values = shap_values[:, :, 1]

    row_values = shap_values[0]
    order = np.argsort(-np.abs(row_values))[:top_n]

    contributions = []
    for idx in order:
        contributions.append({
            "feature": feature_names[idx],
            "shap_value": float(row_values[idx]),
            "direction": "increases risk" if row_values[idx] > 0 else "decreases risk",
        })
    return contributions
