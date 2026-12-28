import pandas as pd

from src.config import SCENARIO_EARLY
from src.preprocessing import get_feature_columns
from src.train import _class_weight_ratio, get_candidate_models


def test_class_weight_ratio_reflects_imbalance():
    y = pd.Series([0, 0, 0, 1])
    assert _class_weight_ratio(y) == 3.0


def test_class_weight_ratio_handles_balanced_classes():
    y = pd.Series([0, 1])
    assert _class_weight_ratio(y) == 1.0


def test_get_candidate_models_includes_required_baselines():
    y_train = pd.Series([0, 0, 0, 1, 1])
    candidates = get_candidate_models(y_train)
    assert "dummy_classifier" in candidates
    assert "logistic_regression" in candidates
    assert "random_forest" in candidates
    assert "gradient_boosting" in candidates


def test_early_stage_feature_columns_exclude_grades():
    categorical, numerical = get_feature_columns(SCENARIO_EARLY)
    assert "G1" not in numerical
    assert "G2" not in numerical
    assert "G3" not in numerical
