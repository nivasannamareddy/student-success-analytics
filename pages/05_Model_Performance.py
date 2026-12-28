"""Model Performance — comparison table, evaluation plots, fairness audit,
and documented limitations, all generated from actual training/evaluation
artifacts in models/ and reports/."""

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import FIGURES_DIR, METRICS_DIR, MODELS_DIR, SCENARIO_EARLY, SCENARIO_LATER

st.set_page_config(page_title="Model Performance", page_icon="📈", layout="wide")

st.title("Model Performance")

scenario_choice = st.radio(
    "Scenario",
    options=[SCENARIO_EARLY, SCENARIO_LATER],
    format_func=lambda s: "Early-stage" if s == SCENARIO_EARLY else "Later-stage",
    horizontal=True,
)

selection_path = MODELS_DIR / f"{scenario_choice}_model_selection.json"
if not selection_path.exists():
    st.error(f"No model selection summary found for '{scenario_choice}'. Run `make train` first.")
    st.stop()

selection = json.loads(selection_path.read_text())
best_model_name = selection["selected_model"]

st.subheader("Model Comparison (Cross-Validated PR-AUC)")
comparison_df = pd.DataFrame([
    {"Model": name, "CV PR-AUC": round(info["cv_pr_auc"], 4), "Selected": name == best_model_name}
    for name, info in selection["candidates"].items()
]).sort_values("CV PR-AUC", ascending=False).reset_index(drop=True)
st.dataframe(comparison_df, use_container_width=True)
st.caption(f"Selected model: **{best_model_name}** (highest validation PR-AUC, excluding the dummy baseline).")

metrics_path = METRICS_DIR / f"{scenario_choice}_{best_model_name}_test_metrics.json"
if metrics_path.exists():
    metrics = json.loads(metrics_path.read_text())

    st.markdown("---")
    st.subheader("Held-Out Test Set Evaluation")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Accuracy", f"{metrics['accuracy']:.3f}")
    col2.metric("Precision", f"{metrics['precision']:.3f}")
    col3.metric("Recall", f"{metrics['recall']:.3f}")
    col4.metric("ROC-AUC", f"{metrics['roc_auc']:.3f}")
    col5.metric("PR-AUC", f"{metrics['pr_auc']:.3f}")
    st.caption(f"Brier score (calibration quality, lower is better): {metrics['brier_score']:.4f} | "
               f"Test set size: {metrics['n_test_samples']} students "
               f"({metrics['n_positive_class']} at-risk, {metrics['positive_class_rate']*100:.1f}%)")

    st.markdown("---")
    st.subheader("Diagnostic Plots")
    plot_cols = st.columns(4)
    plot_files = [
        ("confusion_matrix", "Confusion Matrix"),
        ("roc_curve", "ROC Curve"),
        ("pr_curve", "Precision-Recall Curve"),
        ("calibration_curve", "Calibration Curve"),
    ]
    for col, (suffix, label) in zip(plot_cols, plot_files):
        img_path = FIGURES_DIR / f"{scenario_choice}_{best_model_name}_{suffix}.png"
        if img_path.exists():
            col.image(str(img_path), caption=label, use_container_width=True)

    shap_path = FIGURES_DIR / f"{scenario_choice}_{best_model_name}_shap_summary.png"
    if shap_path.exists():
        st.markdown("---")
        st.subheader("Global Feature Importance (SHAP)")
        st.image(str(shap_path), use_container_width=False)
        st.caption(
            "SHAP values show each feature's average contribution to model predictions. "
            "These are statistical associations learned from historical data, not causal claims."
        )
else:
    st.warning("Test metrics not found. Run `make evaluate` to generate them.")

fairness_path = METRICS_DIR / f"{scenario_choice}_fairness_audit.json"
if fairness_path.exists():
    st.markdown("---")
    st.subheader("Fairness Assessment")
    fairness = json.loads(fairness_path.read_text())
    for attribute, records in fairness.items():
        st.write(f"**By {attribute}**")
        subgroup_df = pd.DataFrame(records)
        st.dataframe(subgroup_df, use_container_width=True)
        unreliable = subgroup_df[~subgroup_df["reliable_sample_size"]]
        if not unreliable.empty:
            st.caption(
                f"⚠️ Groups with fewer than 30 samples ({', '.join(unreliable['group'])}) have "
                "unreliable metric estimates and should not be used to draw fairness conclusions."
            )

st.markdown("---")
st.subheader("Model Limitations")
st.markdown(
    """
    - Trained on historical data from two Portuguese secondary schools (2005-2006); not validated on any U.S. student population.
    - The target label (`at_risk`) is derived from a final-grade threshold, not a confirmed dropout or disengagement event.
    - Subgroup sample sizes for some demographic categories are small, limiting the statistical reliability of fairness estimates for those groups.
    - Predictions are probabilistic estimates and carry uncertainty; they should never be the sole basis for a decision about a student.
    """
)
