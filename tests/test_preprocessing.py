
from src.config import SCENARIO_EARLY, SCENARIO_LATER, TARGET_COLUMN
from src.data_ingestion import load_math_and_portuguese
from src.feature_engineering import ENGINEERED_NUMERICAL_FEATURES
from src.preprocessing import (
    build_combined_dataset,
    build_feature_target_frame,
    build_preprocessing_pipeline,
    get_feature_columns,
    get_raw_input_columns,
    split_data,
)


def _combined():
    math_df, por_df = load_math_and_portuguese()
    return build_combined_dataset(math_df, por_df)


def test_combined_dataset_row_count():
    combined = _combined()
    assert len(combined) == 395 + 649


def test_target_derived_correctly_from_g3():
    combined = _combined()
    assert set(combined[TARGET_COLUMN].unique()) <= {0, 1}
    assert (combined.loc[combined["G3"] < 10, TARGET_COLUMN] == 1).all()
    assert (combined.loc[combined["G3"] >= 10, TARGET_COLUMN] == 0).all()


def test_early_scenario_excludes_all_grades():
    combined = _combined()
    frame = build_feature_target_frame(combined, SCENARIO_EARLY)
    assert "G1" not in frame.columns
    assert "G2" not in frame.columns
    assert "G3" not in frame.columns


def test_later_scenario_excludes_only_g3():
    combined = _combined()
    frame = build_feature_target_frame(combined, SCENARIO_LATER)
    assert "G1" in frame.columns
    assert "G2" in frame.columns
    assert "G3" not in frame.columns


def test_split_has_no_student_group_leakage():
    combined = _combined()
    frame = build_feature_target_frame(combined, SCENARIO_EARLY)
    train_frame, test_frame = split_data(frame, test_size=0.2)
    overlap = set(train_frame["student_group_id"]) & set(test_frame["student_group_id"])
    assert overlap == set()
    assert len(train_frame) + len(test_frame) == len(frame)


def test_raw_input_columns_exclude_engineered_features():
    for scenario in (SCENARIO_EARLY, SCENARIO_LATER):
        raw_columns = get_raw_input_columns(scenario)
        for engineered in ENGINEERED_NUMERICAL_FEATURES:
            assert engineered not in raw_columns, (
                f"{engineered} should not be a required raw input column for {scenario} — "
                "it must be derivable from base attributes alone, not supplied by the caller"
            )


def test_preprocessing_pipeline_fits_and_transforms():
    categorical, numerical = get_feature_columns(SCENARIO_EARLY)
    combined = _combined()
    frame = build_feature_target_frame(combined, SCENARIO_EARLY)
    pipeline = build_preprocessing_pipeline(categorical, numerical)

    transformed = pipeline.fit_transform(frame[categorical + numerical])
    assert transformed.shape[0] == len(frame)
