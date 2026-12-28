import pandas as pd

from src.data_ingestion import load_math_and_portuguese
from src.data_validation import run_data_quality_report, validate_schema


def test_real_data_passes_schema_validation():
    math_df, por_df = load_math_and_portuguese()
    assert validate_schema(math_df) == []
    assert validate_schema(por_df) == []


def test_schema_violation_detected_on_missing_column():
    bad_df = pd.DataFrame({"school": ["GP"], "sex": ["F"]})
    violations = validate_schema(bad_df)
    assert len(violations) > 0


def test_quality_report_flags_duplicates():
    df = pd.DataFrame({"school": ["GP", "GP"], "sex": ["F", "F"]})
    report = run_data_quality_report(df, "test_subject")
    assert report.duplicate_row_count == 1


def test_quality_report_flags_missing_values():
    df = pd.DataFrame({"school": ["GP", None], "sex": ["F", "M"]})
    report = run_data_quality_report(df, "test_subject")
    assert report.missing_value_counts.get("school") == 1
