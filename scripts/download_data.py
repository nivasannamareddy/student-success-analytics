"""Downloads the UCI Student Performance dataset and extracts the raw CSVs.

Source: https://archive.ics.uci.edu/dataset/320/student+performance
Citation: P. Cortez and A. Silva. Using Data Mining to Predict Secondary
School Student Performance. In A. Brito and J. Teixeira Eds., Proceedings
of 5th FUture BUsiness TEChnology Conference (FUBUTEC 2008) pp. 5-12,
Porto, Portugal, April 2008.
"""

import io
import sys
import zipfile
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_RAW_DIR, UCI_DATASET_URL
from src.utils import get_logger

logger = get_logger(__name__)


def download_dataset() -> None:
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)

    expected_files = {"student-mat.csv", "student-por.csv", "student.txt", "student-merge.R"}
    existing = {f.name for f in DATA_RAW_DIR.iterdir() if f.is_file()}
    if expected_files.issubset(existing):
        logger.info("Raw dataset files already present in %s. Skipping download.", DATA_RAW_DIR)
        return

    logger.info("Downloading UCI Student Performance dataset from %s", UCI_DATASET_URL)
    response = requests.get(UCI_DATASET_URL, timeout=60)
    response.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(response.content)) as outer_zip:
        names = outer_zip.namelist()
        logger.info("Archive contents: %s", names)

        for name in names:
            if name.endswith("student.zip"):
                with outer_zip.open(name) as inner_file:
                    inner_bytes = inner_file.read()
                with zipfile.ZipFile(io.BytesIO(inner_bytes)) as inner_zip:
                    _extract_target_csvs(inner_zip)
                return

        # Some mirrors serve the CSVs directly at the top level.
        _extract_target_csvs(outer_zip)


def _extract_target_csvs(zf: zipfile.ZipFile) -> None:
    target_names = {"student-mat.csv", "student-por.csv", "student.txt", "student-merge.R"}
    for member in zf.namelist():
        base_name = Path(member).name
        if base_name in target_names:
            with zf.open(member) as source, open(DATA_RAW_DIR / base_name, "wb") as target:
                target.write(source.read())
            logger.info("Extracted %s", base_name)


if __name__ == "__main__":
    download_dataset()
    missing = [
        name for name in ("student-mat.csv", "student-por.csv", "student.txt", "student-merge.R")
        if not (DATA_RAW_DIR / name).exists()
    ]
    if missing:
        logger.error("Missing expected files after download: %s", missing)
        sys.exit(1)
    logger.info("Dataset download complete.")
