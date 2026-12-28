"""Captures genuine screenshots of the running Streamlit dashboard and
FastAPI docs using Playwright. Requires both servers to already be running
(see Makefile `make dashboard` / `make api`)."""

import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import REPORTS_DIR

SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"

STREAMLIT_BASE = "http://localhost:8501"
API_BASE = "http://localhost:8000"

PAGES = [
    ("executive_overview", f"{STREAMLIT_BASE}/Executive_Overview", None),
    ("student_analytics", f"{STREAMLIT_BASE}/Student_Analytics", None),
    ("individual_prediction", f"{STREAMLIT_BASE}/Individual_Prediction", None),
    ("batch_prediction", f"{STREAMLIT_BASE}/Batch_Prediction", None),
    # Model Performance covers model comparison, SHAP explainability, and the
    # fairness audit on one page (see docs/USER_GUIDE.md); captured once in
    # full and again scrolled to each specific section for distinct screenshots.
    ("model_performance", f"{STREAMLIT_BASE}/Model_Performance", None),
    ("model_comparison", f"{STREAMLIT_BASE}/Model_Performance", "Model Comparison"),
    ("explainable_ai", f"{STREAMLIT_BASE}/Model_Performance", "Global Feature Importance"),
    ("fairness_analysis", f"{STREAMLIT_BASE}/Model_Performance", "Fairness Assessment"),
    ("project_information", f"{STREAMLIT_BASE}/Project_Information", None),
    ("api_documentation", f"{API_BASE}/docs", None),
]


def main() -> None:
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 1000})

        for name, url, scroll_to_text in PAGES:
            page.goto(url, wait_until="networkidle", timeout=30000)
            time.sleep(2)
            if scroll_to_text:
                try:
                    locator = page.get_by_text(scroll_to_text, exact=False).first
                    locator.scroll_into_view_if_needed(timeout=10000)
                    time.sleep(1)
                except Exception as exc:
                    print(f"Could not scroll to '{scroll_to_text}' on {name}: {exc}")
            output_path = SCREENSHOTS_DIR / f"{name}.png"
            full_page = scroll_to_text is None
            page.screenshot(path=str(output_path), full_page=full_page)
            print(f"Captured {name} -> {output_path}")

        browser.close()


if __name__ == "__main__":
    main()
