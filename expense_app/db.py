"""SQLite storage for expense claims. Plain sqlite3, no ORM."""

import os
import sqlite3

DEFAULT_DB_PATH = "expenses.db"


def get_db_path() -> str:
    # Read on every call so tests can point each run at a fresh temporary file.
    return os.environ.get("EXPENSE_DB_PATH", DEFAULT_DB_PATH)


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS claims (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            employee     TEXT    NOT NULL,
            description  TEXT    NOT NULL,
            amount_cents INTEGER NOT NULL,
            status       TEXT    NOT NULL CHECK (status IN ('approved', 'rejected')),
            created_at   TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    return conn


def save_claim(employee: str, description: str, amount_cents: int, status: str) -> dict:
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO claims (employee, description, amount_cents, status) VALUES (?, ?, ?, ?)",
            (employee, description, amount_cents, status),
        )
        row = conn.execute("SELECT * FROM claims WHERE id = ?", (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


def list_claims() -> list[dict]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM claims ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]
