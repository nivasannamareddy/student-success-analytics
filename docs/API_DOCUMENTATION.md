# API Documentation

Base URL (local development): `http://localhost:8000`

Interactive OpenAPI docs are served at `/docs` (Swagger UI) and `/redoc`
(ReDoc) whenever the API is running.

## GET /health

Liveness check.

**Response 200**
```json
{"status": "ok", "database_connected": true}
```

## GET /model-info

Returns the selected model and validation metrics for each scenario.

**Response 200**
```json
[
  {
    "scenario": "early_stage",
    "model_name": "logistic_regression",
    "version_tag": "v1.0.0",
    "cv_pr_auc": 0.5086,
    "test_pr_auc": 0.5656
  },
  {
    "scenario": "later_stage",
    "model_name": "xgboost",
    "version_tag": "v1.0.0",
    "cv_pr_auc": 0.9167,
    "test_pr_auc": 0.9391
  }
]
```

## POST /predict

Scores a single student.

**Request body**
```json
{
  "scenario": "early_stage",
  "student": {
    "school": "GP", "sex": "F", "age": 16, "address": "U", "famsize": "GT3",
    "Pstatus": "T", "Medu": 3, "Fedu": 2, "Mjob": "services", "Fjob": "other",
    "reason": "course", "guardian": "mother", "traveltime": 1, "studytime": 2,
    "failures": 0, "schoolsup": "no", "famsup": "yes", "paid": "no",
    "activities": "yes", "nursery": "yes", "higher": "yes", "internet": "yes",
    "romantic": "no", "famrel": 4, "freetime": 3, "goout": 3, "Dalc": 1,
    "Walc": 2, "health": 4, "absences": 4, "subject": "math"
  }
}
```

For `later_stage`, also include `"G1"` and `"G2"` (integers 0-20).

**Response 200**
```json
{
  "scenario": "early_stage",
  "probability_at_risk": 0.31,
  "predicted_at_risk": 0,
  "support_priority": "Moderate",
  "suggested_support_options": ["..."],
  "disclaimer": "This prediction is a decision-support estimate..."
}
```

**Response 422** — validation failure (out-of-range or missing field), with
a `detail` field describing the issue.

**Response 503** — the requested scenario's model has not been trained yet.

## POST /predict/batch

Scores a list of student records.

**Query parameter**: `scenario` (`early_stage` or `later_stage`)

**Request body**: a JSON array of student objects (same schema as `/predict`).

**Response 200**
```json
{
  "summary": {
    "scenario": "early_stage",
    "n_records": 2,
    "n_predicted_at_risk": 1,
    "mean_probability_at_risk": 0.41
  },
  "predictions": [ { "...": "per-record fields plus probability_at_risk, predicted_at_risk, support_priority" } ]
}
```

**Response 422** — empty record list, unknown scenario, or missing columns.

## Testing the API

```bash
source .venv/bin/activate
uvicorn api.main:app --reload
# in another terminal
curl http://localhost:8000/health
pytest tests/test_api.py -v
```
