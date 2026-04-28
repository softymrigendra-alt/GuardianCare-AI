import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from app.core.config import DB_PATH, DEFAULT_PATIENT_ID


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create MVP tables and seed one mock patient for the dashboard."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS patients (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                conditions TEXT NOT NULL,
                medications TEXT NOT NULL,
                notes TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                anomaly_type TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                explanation TEXT NOT NULL,
                suggested_action TEXT NOT NULL,
                payload TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO patients
            (id, name, age, conditions, medications, notes)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                DEFAULT_PATIENT_ID,
                "Asha Mehta",
                67,
                json.dumps(["Type 2 diabetes", "Atrial fibrillation history"]),
                json.dumps(["Metformin", "Apixaban"]),
                "Lives alone; daughter is emergency contact. Uses Omate wearable continuously.",
            ),
        )


def get_patient(patient_id: str = DEFAULT_PATIENT_ID) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
    if row is None:
        return {}
    patient = dict(row)
    patient["conditions"] = json.loads(patient["conditions"])
    patient["medications"] = json.loads(patient["medications"])
    return patient


def insert_alert(alert: dict[str, Any]) -> dict[str, Any]:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO alerts
            (patient_id, timestamp, anomaly_type, risk_level, explanation, suggested_action, payload)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                alert["patient_id"],
                alert.get("timestamp") or datetime.now(timezone.utc).isoformat(),
                alert["anomaly_type"],
                alert["risk_level"],
                alert["explanation"],
                alert["suggested_action"],
                json.dumps(alert["payload"]),
            ),
        )
        alert["id"] = cursor.lastrowid
    return alert


def get_alerts(limit: int = 20) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM alerts ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    alerts = []
    for row in rows:
        item = dict(row)
        item["payload"] = json.loads(item["payload"])
        alerts.append(item)
    return alerts
