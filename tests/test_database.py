import importlib

import pytest


@pytest.fixture
def db_module(tmp_path, monkeypatch):
    import src.config as config
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test_app.sqlite")

    import src.database as database
    importlib.reload(database)
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test_app.sqlite")
    database.init_database()
    return database


def test_init_database_creates_tables(db_module):
    with db_module.get_connection() as conn:
        tables = {row["name"] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()}
    assert {"prediction_log", "model_version", "app_event"}.issubset(tables)


def test_log_prediction_increments_count(db_module):
    assert db_module.get_prediction_log_count() == 0
    db_module.log_prediction("early_stage", "v1.0.0", 0.42, 0, "Moderate", "test")
    assert db_module.get_prediction_log_count() == 1


def test_log_prediction_contains_no_identifying_fields(db_module):
    db_module.log_prediction("early_stage", "v1.0.0", 0.75, 1, "High", "test")
    with db_module.get_connection() as conn:
        row = dict(conn.execute("SELECT * FROM prediction_log").fetchone())
    identifying_fields = {"name", "student_id", "ssn", "email", "address"}
    assert identifying_fields.isdisjoint(row.keys())


def test_register_model_version_deactivates_previous(db_module):
    db_module.register_model_version("early_stage", "random_forest", "v1.0.0", cv_pr_auc=0.5)
    db_module.register_model_version("early_stage", "xgboost", "v1.0.1", cv_pr_auc=0.6)
    active = db_module.get_active_model_versions()
    early_versions = [v for v in active if v["scenario"] == "early_stage"]
    assert len(early_versions) == 1
    assert early_versions[0]["model_name"] == "xgboost"


def test_log_event_records_event(db_module):
    db_module.log_event("test_event", {"key": "value"})
    with db_module.get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) AS c FROM app_event").fetchone()["c"]
    assert count == 1
