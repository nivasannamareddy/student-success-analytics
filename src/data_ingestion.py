"""Loads raw UCI Student Performance CSVs into memory with basic sanity checks."""

import pandas as pd

from src.config import MATH_RAW_FILE, PORTUGUESE_RAW_FILE
from src.utils import get_logger

logger = get_logger(__name__)


def load_raw_dataset(path, subject: str) -> pd.DataFrame:
    """Loads a single raw UCI CSV (semicolon-delimited) and tags its subject."""
    if not path.exists():
        raise FileNotFoundError(
            f"Raw dataset file not found at {path}. "
            "Run `python scripts/download_data.py` first."
        )

    df = pd.read_csv(path, sep=";")
    df["subject"] = subject
    logger.info("Loaded %s: %d rows, %d columns", path.name, df.shape[0], df.shape[1])
    return df


def load_math_and_portuguese() -> tuple[pd.DataFrame, pd.DataFrame]:
    math_df = load_raw_dataset(MATH_RAW_FILE, "math")
    por_df = load_raw_dataset(PORTUGUESE_RAW_FILE, "portuguese")
    return math_df, por_df


if __name__ == "__main__":
    math_df, por_df = load_math_and_portuguese()
    logger.info("Math dataset shape: %s", math_df.shape)
    logger.info("Portuguese dataset shape: %s", por_df.shape)
