"""FastAPI backend for the Student Success Analytics system.

Uses the same saved preprocessing/prediction pipelines (src/predict.py) as
the Streamlit dashboard, so both surfaces return identical results for
identical inputs.
"""

import json
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from api.analytics import router as analytics_router
from api.schemas import (
    BatchPredictionSummary,
    HealthResponse,
    ModelInfoResponse,
    PredictionRequest,
    PredictionResponse,
)
from src.config import FIGURES_DIR, MODELS_DIR, PROJECT_ROOT
from src.database import get_connection, init_database, log_event, log_prediction
from src.predict import predict_batch, predict_single
from src.utils import get_logger

logger = get_logger(__name__)

MODEL_VERSION = "v1.0.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_database()
    log_event("api_startup", {"version": MODEL_VERSION})
    yield


app = FastAPI(
    title="Student Success Analytics API",
    description=(
        "Decision-support API for early identification of students who may "
        "benefit from additional academic support. Predictions are "
        "statistical estimates intended for human review, not automated "
        "educational decisions."
    ),
    version=MODEL_VERSION,
    lifespan=lifespan,
)

_DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:4173",
    "https://edulens.online",
    "https://www.edulens.online",
    "https://edulens-dashboard.onrender.com",
]
_allowed_origins_env = os.environ.get("ALLOWED_ORIGINS", "")
ALLOWED_ORIGINS = (
    [origin.strip() for origin in _allowed_origins_env.split(",") if origin.strip()]
    or _DEFAULT_ALLOWED_ORIGINS
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response

app.include_router(analytics_router)

if FIGURES_DIR.exists():
    app.mount("/static/figures", StaticFiles(directory=str(FIGURES_DIR)), name="figures")

_deliverables_dir = PROJECT_ROOT / "reports"
if _deliverables_dir.exists():
    app.mount("/static/reports", StaticFiles(directory=str(_deliverables_dir)), name="reports")

_samples_dir = PROJECT_ROOT / "data" / "samples"
if _samples_dir.exists():
    app.mount("/static/samples", StaticFiles(directory=str(_samples_dir)), name="samples")


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health() -> HealthResponse:
    """Liveness check: confirms the API process and database are reachable."""
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        db_ok = True
    except Exception as exc:
        logger.error("Database health check failed: %s", exc)
        db_ok = False
    return HealthResponse(status="ok" if db_ok else "degraded", database_connected=db_ok)


@app.get("/model-info", response_model=list[ModelInfoResponse], tags=["System"])
def model_info() -> list[ModelInfoResponse]:
    """Returns metadata (selected model, validation PR-AUC) for each scenario."""
    responses = []
    for scenario in ("early_stage", "later_stage"):
        summary_path = MODELS_DIR / f"{scenario}_model_selection.json"
        if not summary_path.exists():
            continue
        summary = json.loads(summary_path.read_text())
        best_name = summary["selected_model"]
        cv_pr_auc = summary["candidates"][best_name]["cv_pr_auc"]

        test_metrics_path = next(
            (MODELS_DIR.parent / "reports" / "metrics").glob(f"{scenario}_{best_name}_test_metrics.json"), None
        )
        test_pr_auc = None
        if test_metrics_path and test_metrics_path.exists():
            test_pr_auc = json.loads(test_metrics_path.read_text()).get("pr_auc")

        responses.append(ModelInfoResponse(
            scenario=scenario, model_name=best_name, version_tag=MODEL_VERSION,
            cv_pr_auc=cv_pr_auc, test_pr_auc=test_pr_auc,
        ))
    return responses


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
def predict(request: PredictionRequest) -> PredictionResponse:
    """Runs a single-student prediction for the requested scenario."""
    try:
        result = predict_single(request.scenario, request.student)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    log_prediction(
        scenario=result["scenario"], model_version=MODEL_VERSION,
        probability_at_risk=result["probability_at_risk"],
        predicted_at_risk=result["predicted_at_risk"],
        support_priority=result["support_priority"], source="api",
    )
    return PredictionResponse(**result)


@app.post("/predict/batch", tags=["Prediction"])
def predict_batch_endpoint(scenario: str, records: list[dict]) -> JSONResponse:
    """Runs predictions for a list of student records and returns a summary
    plus per-record results."""
    if scenario not in ("early_stage", "later_stage"):
        raise HTTPException(status_code=422, detail=f"Unknown scenario: {scenario}")
    if not records:
        raise HTTPException(status_code=422, detail="No records provided.")

    try:
        input_df = pd.DataFrame(records)
        result_df = predict_batch(scenario, input_df)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    for _, row in result_df.iterrows():
        log_prediction(
            scenario=scenario, model_version=MODEL_VERSION,
            probability_at_risk=float(row["probability_at_risk"]),
            predicted_at_risk=int(row["predicted_at_risk"]),
            support_priority=row["support_priority"], source="api_batch",
        )

    summary = BatchPredictionSummary(
        scenario=scenario,
        n_records=len(result_df),
        n_predicted_at_risk=int(result_df["predicted_at_risk"].sum()),
        mean_probability_at_risk=float(result_df["probability_at_risk"].mean()),
    )
    return JSONResponse(content={
        "summary": summary.model_dump(),
        "predictions": json.loads(result_df.to_json(orient="records")),
    })
