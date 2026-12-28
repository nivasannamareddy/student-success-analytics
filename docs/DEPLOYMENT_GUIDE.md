# Deployment Guide

## Local Development

```bash
git clone <repository-url>
cd student-success-analytics
make setup
make data
make train
make evaluate
make dashboard   # http://localhost:8501
make api         # http://localhost:8000 (separate terminal)
```

## Docker

Build and run the dashboard and API as separate services:

```bash
docker compose up --build
```

- Dashboard: http://localhost:8501
- API: http://localhost:8000/docs

Verified directly: the image was built from this `Dockerfile` and both
services were run as standalone containers (`uvicorn api.main:app` and the
default `streamlit run app.py` command) with `data/`, `models/`, and
`reports/` mounted as volumes. `/health` returned
`{"status": "ok", "database_connected": true}` and `/model-info` returned
both scenarios' real metrics from inside the container; the dashboard's
root page returned HTTP 200. XGBoost, LightGBM, and SHAP all imported
correctly in the `python:3.12-slim` base image with no missing system
libraries.

Data, models, and reports are mounted as volumes so artifacts generated
inside the container (or via `make train` on the host) persist and are
shared between services.

Model training is not run automatically inside the container build — run
`make data && make train && make evaluate` on the host (or `docker compose
run dashboard make data train evaluate`) before first launch so the `models/`
directory is populated.

## Environment Variables

Copy `.env.example` to `.env` and adjust as needed:

```bash
cp .env.example .env
```

| Variable | Purpose | Default |
|---|---|---|
| `API_HOST` / `API_PORT` | FastAPI bind address | `0.0.0.0` / `8000` |
| `STREAMLIT_PORT` | Streamlit port | `8501` |
| `DATABASE_PATH` | SQLite file location | `data/processed/app_data.sqlite` |
| `MODEL_VERSION` | Version tag written to prediction logs | `v1.0.0` |

## Reproducing from a Clean Environment

The full pipeline is deterministic given the pinned dependencies in
`requirements.txt` and the fixed random seed (`src/config.RANDOM_SEED = 42`):

```bash
rm -rf .venv data/raw/*.csv data/processed/* models/* reports/figures/* reports/metrics/*
make setup
make data
make train
make evaluate
make test
```

## CI/CD

`.github/workflows/ci.yml` runs on every push/PR to `main`: installs
dependencies, lints with Ruff, downloads the dataset, builds the processed
data, trains models, and runs the full pytest suite.

## Production Considerations (Not Implemented)

This project is scoped as a technical demonstration. Before any production
use, additionally address: authentication/authorization on the API,
HTTPS termination, structured application logging/monitoring, database
backups, horizontal scaling of the API, and a model-retraining/monitoring
schedule.
