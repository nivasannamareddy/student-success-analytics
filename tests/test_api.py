import pytest
from fastapi.testclient import TestClient

from api.main import app

SAMPLE_STUDENT = {
    "school": "GP", "sex": "F", "age": 16, "address": "U", "famsize": "GT3",
    "Pstatus": "T", "Medu": 3, "Fedu": 2, "Mjob": "services", "Fjob": "other",
    "reason": "course", "guardian": "mother", "traveltime": 1, "studytime": 2,
    "failures": 0, "schoolsup": "no", "famsup": "yes", "paid": "no",
    "activities": "yes", "nursery": "yes", "higher": "yes", "internet": "yes",
    "romantic": "no", "famrel": 4, "freetime": 3, "goout": 3, "Dalc": 1,
    "Walc": 2, "health": 4, "absences": 4, "subject": "math",
}


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_model_info_endpoint(client):
    response = client.get("/model-info")
    assert response.status_code == 200
    scenarios = {entry["scenario"] for entry in response.json()}
    assert "early_stage" in scenarios
    assert "later_stage" in scenarios


def test_predict_endpoint_valid_input(client):
    response = client.post("/predict", json={"scenario": "early_stage", "student": SAMPLE_STUDENT})
    assert response.status_code == 200
    body = response.json()
    assert 0.0 <= body["probability_at_risk"] <= 1.0
    assert body["support_priority"] in ("Low", "Moderate", "High", "Critical")


def test_predict_endpoint_invalid_input_returns_422(client):
    broken_student = dict(SAMPLE_STUDENT)
    broken_student["age"] = 999  # out of allowed range
    response = client.post("/predict", json={"scenario": "early_stage", "student": broken_student})
    assert response.status_code == 422


def test_predict_endpoint_invalid_scenario_returns_422(client):
    response = client.post("/predict", json={"scenario": "nonexistent_scenario", "student": SAMPLE_STUDENT})
    assert response.status_code == 422


def test_predict_batch_endpoint(client):
    response = client.post(
        "/predict/batch?scenario=early_stage",
        json=[SAMPLE_STUDENT, SAMPLE_STUDENT],
    )
    assert response.status_code == 200
    body = response.json()
    assert body["summary"]["n_records"] == 2
    assert len(body["predictions"]) == 2


def test_predict_batch_endpoint_empty_records_returns_422(client):
    response = client.post("/predict/batch?scenario=early_stage", json=[])
    assert response.status_code == 422
