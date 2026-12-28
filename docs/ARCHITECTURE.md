# Architecture

## Overview

```mermaid
flowchart LR
    subgraph Data Pipeline
        A[UCI Raw CSVs] --> B[Validation & Quality Report]
        B --> C[Combine + Leakage-Safe Grouping]
        C --> D[Feature Engineering]
        D --> E[Train/Test Split]
    end

    subgraph Modeling
        E --> F[Candidate Model Training\n+ Cross-Validation]
        F --> G[Best Model Selection\nby PR-AUC]
        G --> H[Held-Out Test Evaluation]
        H --> I[SHAP Explainability]
        H --> J[Fairness Audit]
    end

    subgraph Serving
        G --> K[(Joblib Pipeline\nmodels/)]
        K --> L[Streamlit Dashboard]
        K --> M[FastAPI Service]
        L --> N[(SQLite\nprediction_log)]
        M --> N
    end
```

## Component Responsibilities

| Component | Responsibility |
|---|---|
| `scripts/download_data.py` | Fetches the UCI Student Performance archive and extracts the two raw CSVs |
| `scripts/build_dataset.py` | Runs ingestion, validation, combination, and the leakage-safe split |
| `src/data_ingestion.py` | Loads raw CSVs into DataFrames |
| `src/data_validation.py` | Schema, missing-value, duplicate, and range checks |
| `src/preprocessing.py` | Student grouping, target derivation, ColumnTransformer construction, splitting |
| `src/feature_engineering.py` | Derived numeric features (support_total, parent_edu_avg, social_index) |
| `src/train.py` | Candidate model definitions, cross-validated grid search, model selection |
| `src/evaluate.py` | Held-out metrics and diagnostic plots |
| `src/explainability.py` | SHAP global/local explanations |
| `src/fairness.py` | Subgroup performance auditing |
| `src/predict.py` | Shared single/batch inference logic used by both the dashboard and API |
| `src/database.py` | SQLite schema and access functions |
| `api/main.py`, `api/schemas.py` | FastAPI service and Pydantic validation |
| `app.py`, `pages/*.py` | Streamlit multipage dashboard |

## Why Two Scenarios

The same preprocessing and modeling code path is reused for both scenarios;
only the feature set differs (`src/preprocessing.get_feature_columns`). This
avoids duplicating pipeline logic while keeping the early-stage and
later-stage models fully independent artifacts (`models/early_stage_*` and
`models/later_stage_*`).

## Why Group-Based Splitting

369 unique student groups (covering 751 rows) appear in both the math and
Portuguese raw files, identified by the same 13-attribute key the dataset
authors used in their own merge script (`data/raw/student-merge.R`, which
reports 382 — a row-pair count from a plain join, not unique students; see
`data/SOURCES.md` for why the two numbers differ). If left unhandled, the
same student's record could appear in both the training and test
partitions, leaking information. `src/preprocessing.py` assigns a
`student_group_id` to every row and uses `GroupShuffleSplit` so a student's
records always land entirely in one partition. The split is verified
programmatically in both `scripts/build_dataset.py` and
`tests/test_preprocessing.py`.

## Data Storage

- **Raw data**: `data/raw/` — untouched UCI CSVs.
- **Processed data**: `data/processed/` — combined dataset, per-scenario
  train/test splits, and the SQLite database.
- **Samples**: `data/samples/` — batch-prediction CSV templates derived from
  the real test-set schema.

No personally identifying information exists in any of the UCI source data,
and the application database (`src/database.py`) stores only aggregate
prediction metadata — never student records.

## Database Schema

SQLite database at `data/processed/app_data.sqlite`, initialized by
`src/database.init_database()`. Three tables, defined in
`src/database.SCHEMA`:

### `prediction_log`

Every prediction made via the dashboard or API, logged with non-identifying
fields only.

| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | Autoincrement |
| created_at | TEXT | ISO 8601 UTC timestamp |
| scenario | TEXT | `early_stage` or `later_stage` |
| model_version | TEXT | e.g. `v1.0.0` |
| probability_at_risk | REAL | 0.0-1.0 |
| predicted_at_risk | INTEGER | 0 or 1 |
| support_priority | TEXT | Low / Moderate / High / Critical |
| source | TEXT | `dashboard`, `dashboard_batch`, `api`, or `api_batch` |

### `model_version`

Tracks which trained model is active per scenario over time.

| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | Autoincrement |
| registered_at | TEXT | ISO 8601 UTC timestamp |
| scenario | TEXT | `early_stage` or `later_stage` |
| model_name | TEXT | e.g. `xgboost` |
| version_tag | TEXT | e.g. `v1.0.0` |
| cv_pr_auc | REAL | Cross-validated PR-AUC at registration |
| test_pr_auc | REAL | Held-out test PR-AUC, once evaluated |
| is_active | INTEGER | 1 for the current version per scenario, 0 for superseded ones |

### `app_event`

General application event log (e.g. API startup).

| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | Autoincrement |
| created_at | TEXT | ISO 8601 UTC timestamp |
| event_type | TEXT | e.g. `api_startup` |
| details | TEXT | JSON-encoded event payload |

No table stores student names, IDs, or any other direct identifier — by
design, the schema has no column capable of holding one.
