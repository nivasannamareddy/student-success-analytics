"""Held-out test set evaluation: classification metrics, calibration, and
diagnostic plots saved to reports/figures and reports/metrics."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    PrecisionRecallDisplay,
    RocCurveDisplay,
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from src.config import FIGURES_DIR, METRICS_DIR, TARGET_COLUMN
from src.preprocessing import get_feature_columns
from src.utils import get_logger

logger = get_logger(__name__)


def compute_test_metrics(pipeline, test_frame: pd.DataFrame, scenario: str) -> dict:
    categorical, numerical = get_feature_columns(scenario)
    X_test = test_frame[categorical + numerical]
    y_test = test_frame[TARGET_COLUMN]

    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    metrics = {
        "scenario": scenario,
        "n_test_samples": int(len(y_test)),
        "n_positive_class": int(y_test.sum()),
        "positive_class_rate": float(y_test.mean()),
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "precision": float(precision_score(y_test, y_pred, zero_division=0)),
        "recall": float(recall_score(y_test, y_pred, zero_division=0)),
        "f1_score": float(f1_score(y_test, y_pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, y_proba)),
        "pr_auc": float(average_precision_score(y_test, y_proba)),
        "brier_score": float(brier_score_loss(y_test, y_proba)),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
    }

    logger.info(
        "Test metrics [%s]: accuracy=%.3f precision=%.3f recall=%.3f f1=%.3f roc_auc=%.3f pr_auc=%.3f brier=%.4f",
        scenario, metrics["accuracy"], metrics["precision"], metrics["recall"],
        metrics["f1_score"], metrics["roc_auc"], metrics["pr_auc"], metrics["brier_score"],
    )
    return metrics, y_test, y_proba, y_pred


def save_metrics_json(metrics: dict, scenario: str, model_name: str) -> None:
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    path = METRICS_DIR / f"{scenario}_{model_name}_test_metrics.json"
    payload = {**metrics, "model_name": model_name}
    path.write_text(json.dumps(payload, indent=2))
    logger.info("Saved metrics to %s", path)


def save_evaluation_plots(y_test, y_proba, y_pred, scenario: str, model_name: str) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(5, 5))
    ConfusionMatrixDisplay.from_predictions(
        y_test, y_pred, display_labels=["Not At Risk", "At Risk"], ax=ax, cmap="Blues"
    )
    ax.set_title(f"Confusion Matrix — {scenario} ({model_name})")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / f"{scenario}_{model_name}_confusion_matrix.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5, 5))
    RocCurveDisplay.from_predictions(y_test, y_proba, ax=ax)
    ax.plot([0, 1], [0, 1], linestyle="--", color="gray", linewidth=1)
    ax.set_title(f"ROC Curve — {scenario} ({model_name})")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / f"{scenario}_{model_name}_roc_curve.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5, 5))
    PrecisionRecallDisplay.from_predictions(y_test, y_proba, ax=ax)
    ax.set_title(f"Precision-Recall Curve — {scenario} ({model_name})")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / f"{scenario}_{model_name}_pr_curve.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5, 5))
    prob_true, prob_pred = calibration_curve(y_test, y_proba, n_bins=10, strategy="quantile")
    ax.plot(prob_pred, prob_true, marker="o", label=model_name)
    ax.plot([0, 1], [0, 1], linestyle="--", color="gray", label="Perfectly calibrated")
    ax.set_xlabel("Mean predicted probability")
    ax.set_ylabel("Observed fraction positive")
    ax.set_title(f"Calibration Curve — {scenario} ({model_name})")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / f"{scenario}_{model_name}_calibration_curve.png", dpi=200)
    plt.close(fig)

    logger.info("Saved evaluation plots for %s / %s to %s", scenario, model_name, FIGURES_DIR)
