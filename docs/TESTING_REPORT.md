# Testing Report

**Generated:** 2026-12-28
**Test runner:** pytest 8.3.4
**Linter:** ruff 0.8.4

## Summary

| Metric | Result |
|---|---|
| Total tests | 45 |
| Passed | 45 |
| Failed | 0 |
| Ruff findings | 0 (after auto-fix) |

## Coverage by Area

| Test file | Focus | Tests |
|---|---|---|
| `tests/test_data_ingestion.py` | Raw CSV loading, schema consistency | 2 |
| `tests/test_data_validation.py` | Schema validation, duplicate/missing-value detection | 4 |
| `tests/test_preprocessing.py` | Student combination, target derivation, scenario feature sets, leakage-safe splitting, ColumnTransformer fit/transform, raw-input-column exclusion of engineered features | 7 |
| `tests/test_feature_engineering.py` | Derived feature calculations | 3 |
| `tests/test_train.py` | Class weighting, candidate model registry, scenario feature exclusions | 4 |
| `tests/test_predict.py` | Single and batch prediction, input validation, support-priority bucketing | 6 |
| `tests/test_database.py` | Schema creation, prediction logging, non-identifying field guarantee, model version tracking, event logging | 5 |
| `tests/test_api.py` | `/health`, `/model-info`, `/predict`, `/predict/batch`, invalid-input handling | 7 |
| `tests/test_dashboard_smoke.py` | Automated AppTest run of every dashboard page (app.py + 6 pages), asserting no runtime exception | 7 |

## How to Reproduce

```bash
source .venv/bin/activate
make data        # required for data/preprocessing tests
make train        # required for predict/API tests (models/ must exist)
pytest tests/ -v
ruff check .
```

## Manual Verification Performed

- Streamlit dashboard launched locally (`streamlit run app.py`); all six
  pages loaded and rendered dynamic content without errors (confirmed via
  HTTP 200 responses and Playwright screenshots in `reports/screenshots/`).
- FastAPI service launched locally (`uvicorn api.main:app`); `/health`
  returned `{"status": "ok", "database_connected": true}` and `/docs`
  rendered the OpenAPI UI.
- End-to-end pipeline run from a clean `data/raw/` and `models/` state:
  download → build dataset → train → evaluate → explainability, with no
  manual intervention required.
- Both container images (dashboard and API) built from the project
  `Dockerfile` and run with real `data/`/`models/` volumes mounted; `/health`
  and the dashboard's root page both returned successfully from inside
  Docker, confirming the deployment path actually works rather than just
  being documented.
- The Individual Prediction form was actually submitted (not just loaded)
  via Playwright, confirming the full click → predict → SHAP-explanation
  flow renders a real result (72.2% probability, "High" priority, "At Risk").
- The Batch Prediction page was actually exercised by uploading the real
  downloadable sample CSV template and confirming the summary, results
  table, and download button all render.

## A Bug Found Through Interactive Testing: Batch Upload Over-Validation

Clicking through the Batch Prediction page (not just loading it) surfaced a
real defect: the page's own column-presence check ran against the raw
uploaded CSV *before* engineered features (`support_total`, `parent_edu_avg`,
`social_index`) were derived, so it demanded the user supply those derived
columns themselves — values nobody filling out a form could reasonably know.
Uploading a CSV with only the genuine raw schema was incorrectly rejected
with "Uploaded file is missing required columns." The fix: extracted a
shared `src.preprocessing.get_raw_input_columns()` used by both the
dashboard page and the sample-template generator, so the required-column
check and the downloadable template both reflect only genuine raw inputs.
Covered going forward by
`tests/test_preprocessing.py::test_raw_input_columns_exclude_engineered_features`.
This is reported here rather than silently fixed, since it is exactly the
kind of bug that page-load-only smoke testing (AppTest does not simulate
file uploads) would have missed.

## A Bug the Dashboard Smoke Test Actually Caught

`tests/test_dashboard_smoke.py` uses `streamlit.testing.v1.AppTest` to run
every page headlessly and assert no exception. On first run it caught a real
defect: the Executive Overview page called `plotly.express.scatter(...,
trendline="ols")`, which requires the optional `statsmodels` package — not
in `requirements.txt` — and raised `ModuleNotFoundError` at runtime. The
error occurred below the fold and was not visible in the first manual
Playwright screenshot pass. The fix (removing the unused trendline) is in
`pages/01_Executive_Overview.py`; this is documented here rather than
quietly corrected, since it demonstrates why the automated smoke test is
load-bearing and not redundant with manual screenshot review.

## Known Issues / Unresolved Limitations

- `tests/test_predict.py`, `tests/test_api.py`, and
  `tests/test_dashboard_smoke.py` require trained model artifacts in
  `models/` to exist before running; CI trains models in a prior step to
  satisfy this.
- No automated visual regression testing of dashboard screenshots — visual
  verification was manual during this review.
- Load/performance testing of the API under concurrent load was not
  performed; this is a reasonable next step before any higher-traffic use.
