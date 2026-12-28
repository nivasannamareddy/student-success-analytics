# Model Card

## Model Details

Two independently trained scikit-learn-compatible pipelines (preprocessing +
classifier), selected by 5-fold cross-validated PR-AUC among six candidates:
Dummy, Logistic Regression, Random Forest, Gradient Boosting, XGBoost, and
LightGBM.

| | Early-Stage Scenario | Later-Stage Scenario |
|---|---|---|
| **Selected model** | Logistic Regression | XGBoost |
| **Input features** | Demographics, family, behavior, engagement (no grades) | Same, plus G1 and G2 |
| **Excluded from inputs** | G1, G2, G3 | G3 only |
| **CV PR-AUC** | 0.509 | 0.917 |
| **Training rows** | 831 | 831 |
| **Test rows** | 213 | 213 |
| **Random seed** | 42 | 42 |

Hyperparameters were selected via `GridSearchCV` (scoring = average
precision). Full candidate comparisons are in
`models/early_stage_model_selection.json` and
`models/later_stage_model_selection.json`.

## Intended Use

A decision-support reference for identifying students whose historical
academic/engagement pattern resembles students who underperformed (final
grade below 10/20) in the source dataset. Intended for technical review and
as a methodology template — **not** validated for deployment against any
specific organization's student population.

## Out-of-Scope Use

- Automated decisions without human review.
- Dropout prediction (the dataset does not record dropout).
- Use as the sole basis for disciplinary, enrollment, or resource-allocation
  decisions.
- Deployment on populations outside the dataset's context (Portuguese
  secondary students, 2005-2006) without independent revalidation.

## Held-Out Test Set Performance

| Metric | Early-Stage | Later-Stage |
|---|---|---|
| Accuracy | 0.714 | 0.901 |
| Precision | 0.439 | 0.750 |
| Recall | 0.706 | 0.882 |
| F1 | 0.541 | 0.811 |
| ROC-AUC | 0.818 | 0.976 |
| PR-AUC | 0.566 | 0.939 |
| Brier score | 0.194 | 0.067 |
| Test positives | 51 / 213 (23.9%) | 51 / 213 (23.9%) |

The later-stage model substantially outperforms the early-stage model,
consistent with the expectation that in-course grades (G1, G2) are strong
predictors of the final grade. The early-stage model, which must predict
without any grade information, is markedly weaker — this is an expected and
honestly reported limitation of predicting academic risk before any
in-course performance signal exists, not a modeling defect.

## Calibration

Both models' predicted probabilities were evaluated against observed
outcome frequencies via quantile-binned calibration curves (see
`reports/figures/*_calibration_curve.png`). The later-stage model is
better calibrated (Brier score 0.067 vs. 0.194), which is expected given
its much stronger discriminative signal.

## Explainability

SHAP (TreeExplainer for tree-based models; model-agnostic Explainer for
Logistic Regression) global summary plots are provided per scenario in
`reports/figures/*_shap_summary.png`. Individual predictions in the
dashboard display the top contributing features per student.

SHAP values describe **statistical association** learned by the model, not
a causal effect of any feature on academic outcomes.

## Fairness

Subgroup performance was audited across sex, home address type, parental
cohabitation status, and family size (see `docs/DATA_CARD.md` and
`reports/metrics/*_fairness_audit.json`). None of these attributes are used
as model input features.

## Caveats and Recommendations

- Retrain and revalidate before using with any population other than the
  source dataset.
- The early-stage model's precision (0.439) means roughly 56% of students it
  flags as at-risk are false positives on this test set — appropriate only
  as one low-cost signal among several, not a gatekeeping threshold.
- Monitor for calibration and performance drift if retrained on new data.
