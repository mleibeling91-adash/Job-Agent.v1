import json
import sqlite3
from datetime import date, datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent / "job_agent.db"
DAILY_GUEST_LIMIT = 3


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS usage_limits (
                ip TEXT NOT NULL,
                day TEXT NOT NULL,
                count INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (ip, day)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS admin_analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                fit_score INTEGER NOT NULL,
                job_description TEXT NOT NULL,
                result_json TEXT NOT NULL
            )
            """
        )


def check_and_increment_usage(ip: str) -> tuple[bool, int]:
    """Prüft das Tageslimit für Gäste und erhöht den Zähler bei Erfolg."""
    today = date.today().isoformat()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT count FROM usage_limits WHERE ip = ? AND day = ?",
            (ip, today),
        ).fetchone()

        current = row["count"] if row else 0
        if current >= DAILY_GUEST_LIMIT:
            return False, 0

        if row:
            conn.execute(
                "UPDATE usage_limits SET count = count + 1 WHERE ip = ? AND day = ?",
                (ip, today),
            )
        else:
            conn.execute(
                "INSERT INTO usage_limits (ip, day, count) VALUES (?, ?, 1)",
                (ip, today),
            )

        remaining = DAILY_GUEST_LIMIT - (current + 1)
        return True, remaining


def save_admin_analysis(fit_score: int, job_description: str, result: dict) -> None:
    """Speichert Analysen ausschließlich für Admin-Requests."""
    created_at = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO admin_analyses (created_at, fit_score, job_description, result_json)
            VALUES (?, ?, ?, ?)
            """,
            (
                created_at,
                fit_score,
                job_description,
                json.dumps(result, ensure_ascii=False),
            ),
        )


def get_admin_history(limit: int = 20) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, created_at, fit_score, job_description, result_json
            FROM admin_analyses
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [
        {
            "id": row["id"],
            "created_at": row["created_at"],
            "fit_score": row["fit_score"],
            "job_description": row["job_description"],
            "result": json.loads(row["result_json"]),
        }
        for row in rows
    ]
