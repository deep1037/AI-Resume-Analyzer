import sqlite3
from pathlib import Path
from typing import Any, Dict, List


DB_PATH = Path(__file__).resolve().parents[1] / "resume_analyzer.db"


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with connect() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_name TEXT NOT NULL,
                resume_text TEXT NOT NULL,
                job_description TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_analysis(source_name: str, resume_text: str, job_description: str, result_json: str) -> int:
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO analyses (source_name, resume_text, job_description, result_json) VALUES (?, ?, ?, ?)",
            (source_name, resume_text, job_description, result_json),
        )
        return int(cursor.lastrowid)


def list_analyses(limit: int = 20) -> List[Dict[str, Any]]:
    with connect() as db:
        rows = db.execute(
            "SELECT id, source_name, result_json, created_at FROM analyses ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
