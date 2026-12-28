"""Schema, missing-value, duplicate, and dtype validation for raw student data."""

from dataclasses import dataclass, field

import pandas as pd

from src.utils import get_logger

logger = get_logger(__name__)

EXPECTED_COLUMNS = [
    "school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu",
    "Mjob", "Fjob", "reason", "guardian", "traveltime", "studytime",
    "failures", "schoolsup", "famsup", "paid", "activities", "nursery",
    "higher", "internet", "romantic", "famrel", "freetime", "goout",
    "Dalc", "Walc", "health", "absences", "G1", "G2", "G3",
]

EXPECTED_NUMERIC_RANGES = {
    "age": (15, 22),
    "Medu": (0, 4),
    "Fedu": (0, 4),
    "traveltime": (1, 4),
    "studytime": (1, 4),
    "failures": (0, 4),
    "famrel": (1, 5),
    "freetime": (1, 5),
    "goout": (1, 5),
    "Dalc": (1, 5),
    "Walc": (1, 5),
    "health": (1, 5),
    "absences": (0, 93),
    "G1": (0, 20),
    "G2": (0, 20),
    "G3": (0, 20),
}


@dataclass
class DataQualityReport:
    subject: str
    row_count: int
    column_count: int
    missing_value_counts: dict = field(default_factory=dict)
    duplicate_row_count: int = 0
    schema_violations: list = field(default_factory=list)
    range_violations: dict = field(default_factory=dict)

    @property
    def is_valid(self) -> bool:
        return not self.schema_violations

    def to_dict(self) -> dict:
        return {
            "subject": self.subject,
            "row_count": self.row_count,
            "column_count": self.column_count,
            "missing_value_counts": self.missing_value_counts,
            "duplicate_row_count": self.duplicate_row_count,
            "schema_violations": self.schema_violations,
            "range_violations": self.range_violations,
            "is_valid": self.is_valid,
        }


def validate_schema(df: pd.DataFrame) -> list[str]:
    violations = []
    missing_columns = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing_columns:
        violations.append(f"Missing expected columns: {sorted(missing_columns)}")
    return violations


def validate_dtypes_and_ranges(df: pd.DataFrame) -> dict[str, int]:
    """Counts out-of-documented-range values per numeric column."""
    violations = {}
    for column, (low, high) in EXPECTED_NUMERIC_RANGES.items():
        if column not in df.columns:
            continue
        numeric_column = pd.to_numeric(df[column], errors="coerce")
        out_of_range = ((numeric_column < low) | (numeric_column > high)).sum()
        if out_of_range > 0:
            violations[column] = int(out_of_range)
    return violations


def run_data_quality_report(df: pd.DataFrame, subject: str) -> DataQualityReport:
    schema_violations = validate_schema(df)
    missing_counts = {
        col: int(count) for col, count in df.isna().sum().items() if count > 0
    }
    duplicate_count = int(df.duplicated().sum())
    range_violations = validate_dtypes_and_ranges(df)

    report = DataQualityReport(
        subject=subject,
        row_count=df.shape[0],
        column_count=df.shape[1],
        missing_value_counts=missing_counts,
        duplicate_row_count=duplicate_count,
        schema_violations=schema_violations,
        range_violations=range_violations,
    )

    logger.info(
        "Data quality report for %s: rows=%d missing_cols=%d duplicates=%d valid=%s",
        subject, report.row_count, len(missing_counts), duplicate_count, report.is_valid,
    )
    return report
