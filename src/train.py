"""Trains and compares candidate models for a given scenario, selecting the
best performer on validation data by PR-AUC (appropriate for the imbalanced
at-risk minority class) and persisting the fitted pipeline with Joblib."""

import json

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline

from src.config import MODELS_DIR, RANDOM_SEED, TARGET_COLUMN
from src.preprocessing import build_preprocessing_pipeline, get_feature_columns
from src.utils import get_logger

logger = get_logger(__name__)

try:
    from xgboost import XGBClassifier
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

try:
    from lightgbm import LGBMClassifier
    HAS_LIGHTGBM = True
except ImportError:
    HAS_LIGHTGBM = False


def _class_weight_ratio(y: pd.Series) -> float:
    positive = max(int(y.sum()), 1)
    negative = max(int((1 - y).sum()), 1)
    return negative / positive


def get_candidate_models(y_train: pd.Series) -> dict:
    scale_pos_weight = _class_weight_ratio(y_train)

    candidates = {
        "dummy_classifier": (
            DummyClassifier(strategy="stratified", random_state=RANDOM_SEED),
            {},
        ),
        "logistic_regression": (
            LogisticRegression(max_iter=2000, class_weight="balanced", random_state=RANDOM_SEED),
            {"model__C": [0.01, 0.1, 1.0, 10.0]},
        ),
        "random_forest": (
            RandomForestClassifier(class_weight="balanced", random_state=RANDOM_SEED),
            {
                "model__n_estimators": [200, 400],
                "model__max_depth": [4, 8, None],
            },
        ),
        "gradient_boosting": (
            GradientBoostingClassifier(random_state=RANDOM_SEED),
            {
                "model__n_estimators": [100, 200],
                "model__max_depth": [2, 3],
                "model__learning_rate": [0.05, 0.1],
            },
        ),
    }

    if HAS_XGBOOST:
        candidates["xgboost"] = (
            XGBClassifier(
                eval_metric="logloss",
                random_state=RANDOM_SEED,
                scale_pos_weight=scale_pos_weight,
            ),
            {
                "model__n_estimators": [100, 200],
                "model__max_depth": [3, 4],
                "model__learning_rate": [0.05, 0.1],
            },
        )

    if HAS_LIGHTGBM:
        candidates["lightgbm"] = (
            LGBMClassifier(
                random_state=RANDOM_SEED,
                scale_pos_weight=scale_pos_weight,
                verbosity=-1,
            ),
            {
                "model__n_estimators": [100, 200],
                "model__num_leaves": [15, 31],
                "model__learning_rate": [0.05, 0.1],
            },
        )

    return candidates


def train_scenario_models(train_frame: pd.DataFrame, scenario: str) -> dict:
    """Trains every candidate model for a scenario via cross-validated grid
    search, returning fitted pipelines and their CV scores."""
    categorical, numerical = get_feature_columns(scenario)
    X_train = train_frame[categorical + numerical]
    y_train = train_frame[TARGET_COLUMN]

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    candidates = get_candidate_models(y_train)

    results = {}
    for name, (estimator, param_grid) in candidates.items():
        preprocessor = build_preprocessing_pipeline(categorical, numerical)
        pipeline = Pipeline(steps=[("preprocessor", preprocessor), ("model", estimator)])

        if param_grid:
            search = GridSearchCV(
                pipeline, param_grid, scoring="average_precision", cv=cv, n_jobs=-1,
            )
            search.fit(X_train, y_train)
            best_pipeline = search.best_estimator_
            cv_pr_auc = search.best_score_
            best_params = search.best_params_
        else:
            pipeline.fit(X_train, y_train)
            best_pipeline = pipeline
            scores = []
            for tr_idx, va_idx in cv.split(X_train, y_train):
                fold_pipeline = Pipeline(steps=[
                    ("preprocessor", build_preprocessing_pipeline(categorical, numerical)),
                    ("model", estimator),
                ])
                fold_pipeline.fit(X_train.iloc[tr_idx], y_train.iloc[tr_idx])
                proba = fold_pipeline.predict_proba(X_train.iloc[va_idx])[:, 1]
                scores.append(average_precision_score(y_train.iloc[va_idx], proba))
            cv_pr_auc = float(np.mean(scores))
            best_params = {}

        logger.info("Model '%s' (%s scenario): CV PR-AUC = %.4f", name, scenario, cv_pr_auc)
        results[name] = {
            "pipeline": best_pipeline,
            "cv_pr_auc": cv_pr_auc,
            "best_params": best_params,
        }

    return results


def save_best_model(results: dict, scenario: str) -> dict:
    """Selects the model with highest CV PR-AUC (excluding the dummy
    baseline, which exists only as a reference point) and saves it."""
    non_baseline = {k: v for k, v in results.items() if k != "dummy_classifier"}
    best_name = max(non_baseline, key=lambda name: non_baseline[name]["cv_pr_auc"])
    best_entry = non_baseline[best_name]

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = MODELS_DIR / f"{scenario}_best_model.joblib"
    joblib.dump(best_entry["pipeline"], model_path)

    summary_path = MODELS_DIR / f"{scenario}_model_selection.json"
    summary = {
        "scenario": scenario,
        "selected_model": best_name,
        "selection_metric": "cross_validated_pr_auc",
        "candidates": {
            name: {"cv_pr_auc": entry["cv_pr_auc"], "best_params": entry["best_params"]}
            for name, entry in results.items()
        },
    }
    summary_path.write_text(json.dumps(summary, indent=2))

    logger.info("Saved best model for '%s' scenario: %s -> %s", scenario, best_name, model_path)
    return {"best_name": best_name, "model_path": str(model_path), "summary": summary}
