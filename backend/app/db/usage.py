import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from app.schemas.chat import ChatResponse

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "nexusai.db"


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("""
        CREATE TABLE IF NOT EXISTS usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            provider TEXT NOT NULL,
            model TEXT NOT NULL,
            strategy TEXT NOT NULL,
            fallback_used INTEGER NOT NULL,
            total_tokens INTEGER NOT NULL
        )
    """)
    return connection


def record_usage(response: ChatResponse):
    with closing(connect()) as connection, connection:
        connection.execute(
            """INSERT INTO usage
            (created_at, provider, model, strategy, fallback_used, total_tokens)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (
                datetime.now(timezone.utc).isoformat(),
                response.provider,
                response.model,
                response.strategy,
                int(response.fallback_used),
                response.usage.total_tokens,
            ),
        )


def get_usage(limit: int = 20):
    with closing(connect()) as connection:
        rows = connection.execute(
            "SELECT * FROM usage ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]
