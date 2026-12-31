# Student Success Analytics

AI-powered decision-support system for early identification of students who may benefit from additional academic support, built on the publicly available UCI Student Performance dataset.

**Author:** Nivas Annamareddy — Data Science Fellow, AI Data Analyst
**Context:** Chicago Education Advocacy Cooperative (ChiEAC) Data Science Fellowship

## Business Problem

Educational organizations often identify struggling students only after academic performance has already declined. This project explores whether historical academic, attendance, and engagement data can support **earlier** identification of risk of academic underperformance — framed explicitly as a decision-support signal for human review, not an automated or dropout-prediction system.

## Project Objectives

- Build a reproducible, leakage-safe data pipeline from raw UCI data to model-ready features.
- Compare multiple classification algorithms under rigorous cross-validation and select the best performer by documented criteria.
- Provide model explainability (SHAP) and a documented fairness assessment.
- Deliver the system through both an interactive dashboard and a REST API, sharing identical prediction logic.
- Document every limitation honestly, with no fabricated results or claims of organizational validation.

## Key Features

- Two prediction scenarios: **early-stage** (no grades available) and **later-stage** (early in-course grades available), never using the final grade as a feature.
- Six compared models (Dummy, Logistic Regression, Random Forest, Gradient Boosting, XGBoost, LightGBM) selected by cross-validated PR-AUC.
- SHAP-based global and per-prediction explainability.
- Subgroup fairness audit across sex, address type, parental cohabitation status, and family size — none used as model inputs.
- **EduLens** — a React/TypeScript SaaS dashboard (`frontend/`) covering Executive Overview, Student Analytics, Individual Assessment, Batch Assessment, Intervention Insights, Model Performance, Explainable AI, Fairness Analysis, and Reports/Documentation — served by a FastAPI REST backend (`api/`) with a shared SQLite prediction log.
- A legacy six-page Streamlit dashboard (`app.py`, `pages/`) remains available, sharing the same model and prediction logic.
- 45 passing automated tests (including per-page dashboard smoke tests) and a CI pipeline (GitHub Actions).

## Architecture

```mermaid
flowchart LR
    subgraph Data Pipeline
        A[UCI Raw CSVs] --> B[Validation & Quality Report]
        B --> C[Combine + Leakage-Safe Grouping]
        C --> D[Feature Engineering]
        D --> E[Train/Test Split]
    end

    subgraph Modeling
        E --> F[Candidate Model Training + CV]
        F --> G[Best Model Selection by PR-AUC]
        G --> H[Held-Out Test Evaluation]
        H --> I[SHAP Explainability]
        H --> J[Fairness Audit]
    end

    subgraph Serving
        G --> K[(Joblib Pipeline)]
        K --> M[FastAPI Service]
        M --> L[EduLens React Dashboard]
        M --> O[Legacy Streamlit Dashboard]
        M --> N[(SQLite Prediction Log)]
    end
```

Full detail in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Technology Stack

Python 3.12 · scikit-learn · XGBoost · LightGBM · SHAP · FastAPI · Pydantic · SQLite · Joblib · pandas · Matplotlib / Seaborn / Plotly · pytest · Ruff · Docker
React 19 · TypeScript · Vite · Tailwind CSS v4 · Radix UI · Recharts · Streamlit (legacy dashboard)

## Dataset

**UCI Student Performance Dataset** (Cortez & Silva, 2008) — 395 math + 649 Portuguese course records from two Portuguese secondary schools (2005-2006), 1,044 rows across 662 unique students. CC BY 4.0 licensed. Full attribution, license, and data dictionary in [data/SOURCES.md](data/SOURCES.md) and [data/DATA_DICTIONARY.md](data/DATA_DICTIONARY.md).

## Installation

```bash
git clone <repository-url>
cd student-success-analytics
make setup   # creates .venv and installs pinned dependencies
```

Requires Python 3.12.

## Training Instructions

```bash
make data       # download UCI dataset, build processed data
make train      # train and select the best model per scenario
make evaluate   # evaluate on held-out test data, generate SHAP + fairness artifacts
```

## API Instructions

```bash
make api
# open http://localhost:8000/docs
```

See [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) for endpoint reference and example requests.

## EduLens Dashboard (React/TypeScript)

```bash
cd frontend
npm install
npm run dev
# open http://localhost:5173 (proxies /api and /static to the FastAPI backend on :8000)
```

See [frontend/README.md](frontend/README.md) for structure and environment variables.

## Legacy Streamlit Dashboard

```bash
make dashboard
# open http://localhost:8501
```

## Deployment

- **EduLens dashboard + API:** deployed on [Render](https://render.com) via [render.yaml](render.yaml) (Blueprint) — FastAPI backend as a Python web service, React frontend as a static site, both auto-deploying from `main`.
- **Legacy Streamlit dashboard:** live at [student-success-analytics-epp8zknpmfobt6ubmszsfz.streamlit.app](https://student-success-analytics-epp8zknpmfobt6ubmszsfz.streamlit.app/), deployed on [Streamlit Community Cloud](https://streamlit.io/cloud) from `main`.

## Actual Model Results

Selected by cross-validated PR-AUC among six candidates; evaluated once on a held-out test set of 213 students (51 at-risk, 23.9%).

| Metric | Early-Stage (Logistic Regression) | Later-Stage (XGBoost) |
|---|---|---|
| Accuracy | 0.714 | 0.901 |
| Precision | 0.439 | 0.750 |
| Recall | 0.706 | 0.882 |
| F1 | 0.541 | 0.811 |
| ROC-AUC | 0.818 | 0.976 |
| PR-AUC | 0.566 | 0.939 |
| Brier Score | 0.194 | 0.067 |

The later-stage model, which incorporates two early in-course grades, substantially outperforms the early-stage model that must predict without any grade information — an expected and transparently reported limitation, not a modeling defect. Full candidate comparison in `models/*_model_selection.json`; full evaluation in [docs/MODEL_CARD.md](docs/MODEL_CARD.md).

## Dashboard Screenshots (EduLens)

| Executive Overview | Student Analytics |
|---|---|
| ![Executive Overview](reports/screenshots/redesign/exec_overview.png) | ![Student Analytics](reports/screenshots/redesign/student_analytics.png) |

| Individual Assessment | Batch Assessment |
|---|---|
| ![Individual Assessment](reports/screenshots/redesign/individual.png) | ![Batch Assessment](reports/screenshots/redesign/batch_after_upload.png) |

| Model Performance | Explainable AI (SHAP) |
|---|---|
| ![Model Performance](reports/screenshots/redesign/model_perf.png) | ![Explainable AI](reports/screenshots/redesign/explainability.png) |

| Fairness Analysis | Intervention Insights |
|---|---|
| ![Fairness Analysis](reports/screenshots/redesign/fairness.png) | ![Intervention Insights](reports/screenshots/redesign/insights.png) |

| Command Palette (⌘K) | Reports & Documentation |
|---|---|
| ![Command Palette](reports/screenshots/redesign/command_palette.png) | ![Docs](reports/screenshots/redesign/docs.png) |

| Dark Mode | Responsive (390px / 768px) |
|---|---|
| ![Dark Mode](reports/screenshots/redesign/dark_overview.png) | ![Responsive](reports/screenshots/redesign/responsive_390.png) |

Additional screenshots are in `reports/screenshots/redesign/`.

## Testing Instructions

```bash
make test
```

45/45 tests pass; Ruff reports zero findings. Full report in [docs/TESTING_REPORT.md](docs/TESTING_REPORT.md).

## Limitations

- Trained on historical Portuguese secondary-school data (2005-2006); **not validated on any U.S. student population or any ChiEAC student**.
- The `at_risk` target is a final-grade threshold, not a confirmed dropout or disengagement measurement.
- The early-stage model's precision (0.439) means most of its flags on this test set are false positives — appropriate only as a low-cost triage signal, never a gatekeeping threshold.
- Some demographic subgroups (e.g., `Pstatus = "A"`, n=28) are too small in the test set for statistically reliable fairness conclusions.
- This is a decision-support tool; all predictions require human review before any action is taken.

## Future Improvements

- Validate the methodology on a real, de-identified organizational dataset before any operational use.
- Add authentication and structured monitoring to the API before any shared deployment.
- Extend the fairness audit as more representative data becomes available.

## Dataset Attribution

P. Cortez and A. Silva. *Using Data Mining to Predict Secondary School Student Performance.* Proceedings of 5th FUture BUsiness TEChnology Conference (FUBUTEC 2008), pp. 5-12, Porto, Portugal, 2008. Source: https://archive.ics.uci.edu/dataset/320/student+performance (CC BY 4.0). See [data/SOURCES.md](data/SOURCES.md) for full terms.

## License

Project code is MIT licensed (see [LICENSE](LICENSE)). The UCI dataset retains its own CC BY 4.0 license.
