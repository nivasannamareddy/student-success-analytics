import pandas as pd
import pytest

from src.predict import predict_batch, predict_single, suggested_support_options, support_priority_label

SAMPLE_EARLY_INPUT = {
    "school": "GP", "sex": "F", "age": 16, "address": "U", "famsize": "GT3",
    "Pstatus": "T", "Medu": 3, "Fedu": 2, "Mjob": "services", "Fjob": "other",
    "reason": "course", "guardian": "mother", "traveltime": 1, "studytime": 2,
    "failures": 0, "schoolsup": "no", "famsup": "yes", "paid": "no",
    "activities": "yes", "nursery": "yes", "higher": "yes", "internet": "yes",
    "romantic": "no", "famrel": 4, "freetime": 3, "goout": 3, "Dalc": 1,
    "Walc": 2, "health": 4, "absences": 4, "subject": "math",
}


def test_predict_single_early_stage_returns_valid_probability():
    result = predict_single("early_stage", SAMPLE_EARLY_INPUT)
    assert 0.0 <= result["probability_at_risk"] <= 1.0
    assert result["predicted_at_risk"] in (0, 1)
    assert result["support_priority"] in ("Low", "Moderate", "High", "Critical")
    assert len(result["suggested_support_options"]) > 0


def test_predict_single_later_stage_requires_grades():
    input_row = dict(SAMPLE_EARLY_INPUT, G1=14, G2=15)
    result = predict_single("later_stage", input_row)
    assert 0.0 <= result["probability_at_risk"] <= 1.0


def test_predict_single_missing_field_raises():
    broken_input = dict(SAMPLE_EARLY_INPUT)
    del broken_input["age"]
    with pytest.raises(ValueError):
        predict_single("early_stage", broken_input)


def test_predict_batch_returns_one_row_per_input():
    batch_df = pd.DataFrame([SAMPLE_EARLY_INPUT, SAMPLE_EARLY_INPUT])
    result_df = predict_batch("early_stage", batch_df)
    assert len(result_df) == 2
    assert "probability_at_risk" in result_df.columns
    assert "support_priority" in result_df.columns


def test_support_priority_label_boundaries():
    assert support_priority_label(0.1) == "Low"
    assert support_priority_label(0.3) == "Moderate"
    assert support_priority_label(0.6) == "High"
    assert support_priority_label(0.9) == "Critical"


def test_suggested_support_options_nonempty_for_any_input():
    options = suggested_support_options(0.1, {"studytime": 4, "failures": 0, "absences": 0, "schoolsup": "yes", "higher": "yes"})
    assert len(options) > 0
