"""Subgroup performance auditing for responsible AI review.

Sensitive attributes (sex, address, family structure) are evaluated here to
detect performance disparities, but are never used as model input features
— see src/config.SENSITIVE_ATTRIBUTES and docs/MODEL_CARD.md.
"""

import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score, recall_score

from src.config import SENSITIVE_ATTRIBUTES, TARGET_COLUMN
from src.utils import get_logger

logger = get_logger(__name__)

MIN_SUBGROUP_SIZE = 30


def compute_subgroup_metrics(test_frame: pd.DataFrame, y_pred, y_proba, attribute: str) -> pd.DataFrame:
    frame = test_frame.copy()
    frame["y_pred"] = y_pred
    frame["y_proba"] = y_proba

    rows = []
    for group_value, group_df in frame.groupby(attribute, observed=True):
        y_true_group = group_df[TARGET_COLUMN]
        y_pred_group = group_df["y_pred"]

        n = len(group_df)
        reliable = n >= MIN_SUBGROUP_SIZE

        if y_true_group.nunique() < 2:
            tn = fp = fn = tp = 0
            cm = confusion_matrix(y_true_group, y_pred_group, labels=[0, 1])
            tn, fp, fn, tp = cm.ravel()
        else:
            tn, fp, fn, tp = confusion_matrix(y_true_group, y_pred_group, labels=[0, 1]).ravel()

        false_positive_rate = fp / (fp + tn) if (fp + tn) > 0 else float("nan")
        false_negative_rate = fn / (fn + tp) if (fn + tp) > 0 else float("nan")

        rows.append({
            "attribute": attribute,
            "group": str(group_value),
            "n_samples": int(n),
            "reliable_sample_size": reliable,
            "positive_rate_actual": float(y_true_group.mean()),
            "recall": float(recall_score(y_true_group, y_pred_group, zero_division=0)),
            "f1_score": float(f1_score(y_true_group, y_pred_group, zero_division=0)),
            "false_positive_rate": float(false_positive_rate) if false_positive_rate == false_positive_rate else None,
            "false_negative_rate": float(false_negative_rate) if false_negative_rate == false_negative_rate else None,
        })

    result = pd.DataFrame(rows)
    logger.info("Computed subgroup metrics for attribute '%s' (%d groups)", attribute, len(result))
    return result


def run_fairness_audit(test_frame: pd.DataFrame, y_pred, y_proba) -> dict:
    audit = {}
    for attribute in SENSITIVE_ATTRIBUTES:
        if attribute in test_frame.columns:
            audit[attribute] = compute_subgroup_metrics(test_frame, y_pred, y_proba, attribute).to_dict(orient="records")
    return audit
