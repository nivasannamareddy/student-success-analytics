"""Automated smoke tests for every Streamlit dashboard page using
streamlit.testing.v1.AppTest — runs each page's script in a simulated
session and asserts it renders without raising an exception."""

import pytest
from streamlit.testing.v1 import AppTest

PAGE_PATHS = [
    "app.py",
    "pages/01_Executive_Overview.py",
    "pages/02_Student_Analytics.py",
    "pages/03_Individual_Prediction.py",
    "pages/04_Batch_Prediction.py",
    "pages/05_Model_Performance.py",
    "pages/06_Project_Information.py",
]


@pytest.mark.parametrize("page_path", PAGE_PATHS)
def test_page_runs_without_exception(page_path):
    at = AppTest.from_file(page_path, default_timeout=30)
    at.run()
    assert not at.exception, f"{page_path} raised: {[str(e) for e in at.exception]}"
