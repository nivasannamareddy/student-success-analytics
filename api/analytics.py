"""Read-only analytics endpoints backing the dashboard frontend. All values
are computed directly from the processed dataset and training/evaluation
artifacts already produced by the pipeline — nothing here is fabricated."""

import json
import math
import sys
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_PROCESSED_DIR, METRICS_DIR, MODELS_DIR, SENSITIVE_ATTRIBUTES
from src.explainability import explain_single_prediction
from src.predict import load_model

router = APIRouter(tags=["Analytics"])

_COMBINED_PATH = DATA_PROCESSED_DIR / "combined_students.csv"
_DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"

_NON_IDENTIFYING_COLUMNS = [
    "school", "sex", "age", "address", "famsize", "Pstatus", "subject",
    "Medu", "Fedu", "Mjob", "Fjob", "studytime", "failures", "absences",
    "G1", "G2", "G3", "at_risk", "support_total", "parent_edu_avg", "social_index",
]


def _load_combined() -> pd.DataFrame:
    if not _COMBINED_PATH.exists():
        raise HTTPException(status_code=503, detail="Processed dataset not found. Run `make data` first.")
    return pd.read_csv(_COMBINED_PATH)


def _clean(value):
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    return value


@router.get("/dataset/summary")
def dataset_summary():
    df = _load_combined()

    grade_bins = [0, 5, 10, 15, 20]
    grade_labels = ["0-4 (fail)", "5-9 (fail)", "10-14 (pass)", "15-20 (pass)"]
    grade_buckets = pd.cut(df["G3"], bins=grade_bins, labels=grade_labels, include_lowest=True)
    grade_distribution = [
        {"bucket": label, "count": int(count)}
        for label, count in grade_buckets.value_counts().reindex(grade_labels).items()
    ]

    def support_tier(row):
        score = 0
        if row["failures"] >= 1:
            score += 1
        if row["absences"] >= 10:
            score += 1
        if row["studytime"] <= 1:
            score += 1
        if row["schoolsup"] == "no" and row["at_risk"] == 1:
            score += 1
        if score == 0:
            return "Low"
        if score == 1:
            return "Moderate"
        if score == 2:
            return "High"
        return "Critical"

    df["_support_tier"] = df.apply(support_tier, axis=1)
    tier_order = ["Low", "Moderate", "High", "Critical"]
    support_distribution = [
        {"tier": tier, "count": int(count)}
        for tier, count in df["_support_tier"].value_counts().reindex(tier_order).fillna(0).items()
    ]

    attendance_buckets = pd.cut(
        df["absences"], bins=[-1, 0, 5, 10, 20, 100],
        labels=["0", "1-5", "6-10", "11-20", "20+"],
    )
    attendance_vs_grade = (
        df.assign(_bucket=attendance_buckets)
        .groupby("_bucket", observed=True)
        .agg(avg_grade=("G3", "mean"), at_risk_rate=("at_risk", "mean"), n=("G3", "size"))
        .reset_index()
    )
    attendance_vs_grade_out = [
        {
            "bucket": str(row["_bucket"]),
            "avg_grade": round(float(row["avg_grade"]), 2),
            "at_risk_rate": round(float(row["at_risk_rate"]), 4),
            "n": int(row["n"]),
        }
        for _, row in attendance_vs_grade.iterrows()
    ]

    by_subject = {}
    for subject, group in df.groupby("subject"):
        by_subject[subject] = {
            "n_records": int(len(group)),
            "at_risk_rate": round(float(group["at_risk"].mean()), 4),
            "avg_g3": round(float(group["G3"].mean()), 2),
        }

    return {
        "total_records": int(len(df)),
        "unique_students": int(df["student_group_id"].nunique()),
        "at_risk_count": int(df["at_risk"].sum()),
        "at_risk_rate": round(float(df["at_risk"].mean()), 4),
        "avg_g3": round(float(df["G3"].mean()), 2),
        "avg_absences": round(float(df["absences"].mean()), 2),
        "grade_distribution": grade_distribution,
        "support_priority_distribution": support_distribution,
        "attendance_vs_grade": attendance_vs_grade_out,
        "by_subject": by_subject,
    }


@router.get("/dataset/students")
def dataset_students(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=5, le=1100),
    subject: str | None = None,
    at_risk: int | None = Query(None, ge=0, le=1),
    search: str | None = None,
):
    df = _load_combined()[_NON_IDENTIFYING_COLUMNS].copy()
    df.insert(0, "record_id", df.index)

    if subject:
        df = df[df["subject"] == subject]
    if at_risk is not None:
        df = df[df["at_risk"] == at_risk]
    if search:
        needle = search.strip().lower()
        mask = (
            df["school"].str.lower().str.contains(needle)
            | df["Mjob"].str.lower().str.contains(needle)
            | df["Fjob"].str.lower().str.contains(needle)
            | df["subject"].str.lower().str.contains(needle)
        )
        df = df[mask]

    total = int(len(df))
    start = (page - 1) * page_size
    page_df = df.iloc[start : start + page_size]

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "records": json.loads(page_df.to_json(orient="records")),
    }


class ExplainRequest(BaseModel):
    scenario: str
    student: dict


@router.post("/predict/explain")
def predict_explain(request: ExplainRequest):
    if request.scenario not in ("early_stage", "later_stage"):
        raise HTTPException(status_code=422, detail=f"Unknown scenario: {request.scenario}")

    train_path = DATA_PROCESSED_DIR / f"{request.scenario}_train.csv"
    if not train_path.exists():
        raise HTTPException(status_code=503, detail="Training data not found for background sampling.")

    from src.feature_engineering import add_engineered_features

    try:
        pipeline = load_model(request.scenario)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    train_df = pd.read_csv(train_path)
    background_df = train_df.sample(min(100, len(train_df)), random_state=42)

    row_df = add_engineered_features(pd.DataFrame([request.student]))
    try:
        contributions = explain_single_prediction(pipeline, row_df, request.scenario, background_df)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Explanation failed: {exc}")

    return {"scenario": request.scenario, "contributions": contributions}


@router.get("/metrics/{scenario}")
def scenario_metrics(scenario: str):
    if scenario not in ("early_stage", "later_stage"):
        raise HTTPException(status_code=422, detail=f"Unknown scenario: {scenario}")

    selection_path = MODELS_DIR / f"{scenario}_model_selection.json"
    if not selection_path.exists():
        raise HTTPException(status_code=503, detail=f"No model selection summary for '{scenario}'. Run `make train` first.")
    selection = json.loads(selection_path.read_text())
    best_model_name = selection["selected_model"]

    test_metrics = None
    test_metrics_path = METRICS_DIR / f"{scenario}_{best_model_name}_test_metrics.json"
    if test_metrics_path.exists():
        test_metrics = json.loads(test_metrics_path.read_text())

    fairness = None
    fairness_path = METRICS_DIR / f"{scenario}_fairness_audit.json"
    if fairness_path.exists():
        fairness = json.loads(fairness_path.read_text())

    return {
        "scenario": scenario,
        "selected_model": best_model_name,
        "candidates": selection["candidates"],
        "test_metrics": test_metrics,
        "fairness": fairness,
        "sensitive_attributes": SENSITIVE_ATTRIBUTES,
        "figures": {
            "confusion_matrix": f"{scenario}_{best_model_name}_confusion_matrix.png",
            "roc_curve": f"{scenario}_{best_model_name}_roc_curve.png",
            "pr_curve": f"{scenario}_{best_model_name}_pr_curve.png",
            "calibration_curve": f"{scenario}_{best_model_name}_calibration_curve.png",
            "shap_summary": f"{scenario}_{best_model_name}_shap_summary.png",
        },
    }


@router.get("/docs/list")
def docs_list():
    catalog = [
        ("README.md", "README", "Project overview and key results", Path(__file__).resolve().parent.parent / "README.md"),
        ("MODEL_CARD.md", "Model Card", "Model details, intended use, and limitations", _DOCS_DIR / "MODEL_CARD.md"),
        ("DATA_CARD.md", "Data Card", "Dataset provenance, licensing, and schema", _DOCS_DIR / "DATA_CARD.md"),
        ("ARCHITECTURE.md", "Architecture", "System architecture and database schema", _DOCS_DIR / "ARCHITECTURE.md"),
        ("API_DOCUMENTATION.md", "API Documentation", "REST API endpoint reference", _DOCS_DIR / "API_DOCUMENTATION.md"),
        ("USER_GUIDE.md", "User Guide", "Dashboard usage guide", _DOCS_DIR / "USER_GUIDE.md"),
        ("TESTING_REPORT.md", "Testing Report", "Automated and manual testing results", _DOCS_DIR / "TESTING_REPORT.md"),
        ("DEPLOYMENT_GUIDE.md", "Deployment Guide", "Deployment instructions", _DOCS_DIR / "DEPLOYMENT_GUIDE.md"),
    ]
    return [
        {"id": name, "title": title, "description": desc, "available": path.exists()}
        for name, title, desc, path in catalog
    ]


@router.get("/docs/{doc_id}")
def doc_content(doc_id: str):
    root = Path(__file__).resolve().parent.parent
    candidates = [root / doc_id, _DOCS_DIR / doc_id]
    for path in candidates:
        if path.exists() and path.suffix == ".md" and path.is_relative_to(root):
            return {"id": doc_id, "content": path.read_text()}
    raise HTTPException(status_code=404, detail=f"Document '{doc_id}' not found.")
