"""SQLite persistence for prediction logs, model version tracking, and
application events. Only non-identifying, aggregate prediction information
is stored — no student names, IDs, or other direct identifiers are ever
written to the database. See docs/ARCHITECTURE.md for the schema."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from src.config import DB_PATH
from src.utils import get_logger

logger = get_logger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS prediction_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    scenario TEXT NOT NULL,
    model_version TEXT NOT NULL,
    probability_at_risk REAL NOT NULL,
    predicted_at_risk INTEGER NOT NULL,
    support_priority TEXT NOT NULL,
    source TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS model_version (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    registered_at TEXT NOT NULL,
    scenario TEXT NOT NULL,
    model_name TEXT NOT NULL,
    version_tag TEXT NOT NULL,
    cv_pr_auc REAL,
    test_pr_auc REAL,
    is_active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS app_event (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    event_type TEXT NOT NULL,
    details TEXT
);
"""


@contextmanager
def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_database() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA)
    logger.info("Database initialized at %s", DB_PATH)


def log_prediction(scenario: str, model_version: str, probability_at_risk: float,
                    predicted_at_risk: int, support_priority: str, source: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO prediction_log
               (created_at, scenario, model_version, probability_at_risk,
                predicted_at_risk, support_priority, source)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                datetime.now(timezone.utc).isoformat(),
                scenario, model_version, probability_at_risk,
                predicted_at_risk, support_priority, source,
            ),
        )


def register_model_version(scenario: str, model_name: str, version_tag: str,
                            cv_pr_auc: float | None = None, test_pr_auc: float | None = None) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE model_version SET is_active = 0 WHERE scenario = ?", (scenario,)
        )
        conn.execute(
            """INSERT INTO model_version
               (registered_at, scenario, model_name, version_tag, cv_pr_auc, test_pr_auc, is_active)
               VALUES (?, ?, ?, ?, ?, ?, 1)""",
            (datetime.now(timezone.utc).isoformat(), scenario, model_name, version_tag, cv_pr_auc, test_pr_auc),
        )
    logger.info("Registered model version for '%s': %s (%s)", scenario, model_name, version_tag)


def log_event(event_type: str, details: dict | None = None) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO app_event (created_at, event_type, details) VALUES (?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(), event_type, json.dumps(details or {})),
        )


def get_prediction_log_count() -> int:
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS count FROM prediction_log").fetchone()
        return int(row["count"])


def get_active_model_versions() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM model_version WHERE is_active = 1 ORDER BY scenario"
        ).fetchall()
        return [dict(row) for row in rows]


if __name__ == "__main__":
    init_database()
