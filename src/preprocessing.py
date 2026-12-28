"""Combines the math/Portuguese datasets, builds the target, and defines the
Scikit-learn preprocessing pipeline shared by both prediction scenarios.

Overlap handling: 369 unique student groups in the UCI dataset took both
courses and appear in both raw files (the dataset authors' own merge script
reports 382, which counts joined row-pairs rather than unique students —
see data/SOURCES.md). This module assigns a `student_group_id` to every row
using the 13 demographic attributes documented by the dataset's authors as
sufficient to re-identify the same student across files. Splits are always
performed on `student_group_id` (see `split_data`) so that a student's math
and Portuguese records never land on opposite sides of a train/test
boundary.
"""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import (
    CATEGORICAL_FEATURES,
    GRADE_COLUMNS,
    NUMERICAL_FEATURES,
    RANDOM_SEED,
    RISK_GRADE_THRESHOLD,
    SCENARIO_EARLY,
    SCENARIO_LATER,
    STUDENT_MATCH_KEYS,
    TARGET_COLUMN,
    TEST_SIZE,
)
from src.feature_engineering import ENGINEERED_NUMERICAL_FEATURES, add_engineered_features
from src.utils import get_logger

logger = get_logger(__name__)


def build_combined_dataset(math_df: pd.DataFrame, por_df: pd.DataFrame) -> pd.DataFrame:
    """Concatenates both subject tables, assigns student group IDs, and
    derives the binary academic-risk target from G3."""
    combined = pd.concat([math_df, por_df], ignore_index=True)

    group_ids = combined[STUDENT_MATCH_KEYS].astype(str).agg("|".join, axis=1)
    combined["student_group_id"] = group_ids.factorize()[0]

    group_sizes = combined.groupby("student_group_id")["subject"].transform("size")
    combined["is_overlap_student"] = (group_sizes > 1).astype(int)

    combined[TARGET_COLUMN] = (combined["G3"] < RISK_GRADE_THRESHOLD).astype(int)

    combined = add_engineered_features(combined)

    n_overlap_groups = combined.loc[combined["is_overlap_student"] == 1, "student_group_id"].nunique()
    logger.info(
        "Combined dataset: %d rows (%d math, %d Portuguese), %d students appear in both files",
        combined.shape[0], math_df.shape[0], por_df.shape[0], n_overlap_groups,
    )
    return combined


def get_feature_columns(scenario: str) -> tuple[list[str], list[str]]:
    """Returns (categorical_features, numerical_features) for a scenario."""
    categorical = list(CATEGORICAL_FEATURES)
    numerical = list(NUMERICAL_FEATURES) + ENGINEERED_NUMERICAL_FEATURES

    if scenario == SCENARIO_EARLY:
        pass  # no grade columns included
    elif scenario == SCENARIO_LATER:
        numerical = numerical + ["G1", "G2"]
    else:
        raise ValueError(f"Unknown scenario: {scenario}")

    return categorical, numerical


def get_raw_input_columns(scenario: str) -> list[str]:
    """Returns the model's required feature columns minus engineered ones
    (support_total, parent_edu_avg, social_index), which are derived
    automatically from raw attributes by `add_engineered_features` and
    should never need to be supplied directly by a user or API caller."""
    categorical, numerical = get_feature_columns(scenario)
    return [c for c in categorical + numerical if c not in ENGINEERED_NUMERICAL_FEATURES]


def build_feature_target_frame(combined: pd.DataFrame, scenario: str) -> pd.DataFrame:
    """Selects the feature columns, target, and grouping key for a scenario,
    excluding G3 (and G1/G2 for the early scenario) to avoid label leakage."""
    categorical, numerical = get_feature_columns(scenario)
    columns = categorical + numerical + [TARGET_COLUMN, "student_group_id"]
    frame = combined[columns].copy()

    all_grade_cols_used = set(numerical) & set(GRADE_COLUMNS)
    logger.info(
        "Scenario '%s': %d features (%d categorical, %d numerical), grade inputs used: %s",
        scenario, len(categorical) + len(numerical), len(categorical), len(numerical),
        sorted(all_grade_cols_used) or "none",
    )
    return frame


def build_preprocessing_pipeline(categorical_features: list[str], numerical_features: list[str]) -> ColumnTransformer:
    """Builds the shared ColumnTransformer: one-hot encoding for categoricals,
    standard scaling for numerics. Must be fit only on training data."""
    categorical_transformer = Pipeline(steps=[
        ("onehot", OneHotEncoder(handle_unknown="ignore", drop="if_binary")),
    ])
    numerical_transformer = Pipeline(steps=[
        ("scaler", StandardScaler()),
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("categorical", categorical_transformer, categorical_features),
            ("numerical", numerical_transformer, numerical_features),
        ]
    )
    return preprocessor


def split_data(frame: pd.DataFrame, test_size: float = TEST_SIZE, random_seed: int = RANDOM_SEED):
    """Group-aware train/test split keyed on student_group_id so overlap
    students never appear in both partitions."""
    splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_seed)
    train_idx, test_idx = next(
        splitter.split(frame, groups=frame["student_group_id"])
    )
    train_frame = frame.iloc[train_idx].reset_index(drop=True)
    test_frame = frame.iloc[test_idx].reset_index(drop=True)

    overlap_check = set(train_frame["student_group_id"]) & set(test_frame["student_group_id"])
    if overlap_check:
        raise RuntimeError(f"Leakage detected: {len(overlap_check)} student groups span train/test.")

    logger.info(
        "Split complete: train=%d rows (%.1f%%), test=%d rows (%.1f%%), no group overlap confirmed",
        train_frame.shape[0], 100 * (1 - test_size),
        test_frame.shape[0], 100 * test_size,
    )
    return train_frame, test_frame
