from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


ROOT = Path(__file__).resolve().parents[2]

DEMO_JOBS = (
    {
        "id": "job-001",
        "title": "Build a responsive booking dashboard",
        "description": "Create a clean booking dashboard with calendar views, search, and mobile layouts. "
        "The existing product is built with React and has a REST API.",
        "skills": ["React", "TypeScript", "REST APIs", "responsive design"],
        "budget_min": 900,
        "budget_max": 1500,
        "connects": 8,
        "client_name": "Northstar Studio",
        "risk": "low",
        "fit_score": 91,
        "recommendation": "bid",
    },
    {
        "id": "job-002",
        "title": "Automate monthly finance reports",
        "description": "Turn CSV exports into a repeatable monthly report. Python, data validation, "
        "and clear handover notes are important.",
        "skills": ["Python", "CSV", "data validation", "automation"],
        "budget_min": 500,
        "budget_max": 800,
        "connects": 6,
        "client_name": "Juniper Works",
        "risk": "low",
        "fit_score": 84,
        "recommendation": "bid",
    },
    {
        "id": "job-003",
        "title": "Urgent crypto investment assistant",
        "description": "Move funds between wallets and guarantee a 20% weekly return. No interview; "
        "send a deposit to unlock the contract.",
        "skills": ["crypto", "payments"],
        "budget_min": 1000,
        "budget_max": 5000,
        "connects": 12,
        "client_name": "Unverified Client",
        "risk": "high",
        "fit_score": 18,
        "recommendation": "skip",
    },
    {
        "id": "job-004",
        "title": "Improve an existing FastAPI service",
        "description": "Review a small API, add request validation and tests, and document the changes. "
        "Please explain your approach before making changes.",
        "skills": ["Python", "FastAPI", "Pydantic", "pytest"],
        "budget_min": 700,
        "budget_max": 1100,
        "connects": 7,
        "client_name": "Maple Leaf Labs",
        "risk": "medium",
        "fit_score": 77,
        "recommendation": "review",
    },
    {
        "id": "job-005",
        "title": "Design a product launch identity",
        "description": "Create a visual identity and social templates for a new product launch. "
        "A portfolio of brand design work is requested.",
        "skills": ["brand design", "Figma", "illustration"],
        "budget_min": 1200,
        "budget_max": 2000,
        "connects": 9,
        "client_name": "Cedar & Co.",
        "risk": "low",
        "fit_score": 42,
        "recommendation": "skip",
    },
)


def database_path() -> Path:
    configured = os.getenv("GIGBID_DB_PATH", "data/gigbid.db")
    path = Path(configured)
    return path if path.is_absolute() else ROOT / path


@contextmanager
def connection() -> Iterator[sqlite3.Connection]:
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_db() -> None:
    with connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                skills TEXT NOT NULL,
                budget_min INTEGER NOT NULL,
                budget_max INTEGER NOT NULL,
                connects INTEGER NOT NULL,
                client_name TEXT NOT NULL,
                risk TEXT NOT NULL CHECK (risk IN ('low', 'medium', 'high')),
                fit_score INTEGER NOT NULL CHECK (fit_score BETWEEN 0 AND 100),
                recommendation TEXT NOT NULL CHECK (recommendation IN ('bid', 'review', 'skip')),
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS proposals (
                id TEXT PRIMARY KEY,
                job_id TEXT NOT NULL REFERENCES jobs(id),
                cover_letter TEXT NOT NULL,
                proposed_rate INTEGER,
                status TEXT NOT NULL CHECK (status IN ('drafted', 'approved')),
                idempotency_key TEXT NOT NULL UNIQUE,
                request_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        if conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 0:
            now = datetime.now(timezone.utc).isoformat()
            conn.executemany(
                """
                INSERT INTO jobs (
                    id, title, description, skills, budget_min, budget_max, connects,
                    client_name, risk, fit_score, recommendation, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        job["id"],
                        job["title"],
                        job["description"],
                        json.dumps(job["skills"]),
                        job["budget_min"],
                        job["budget_max"],
                        job["connects"],
                        job["client_name"],
                        job["risk"],
                        job["fit_score"],
                        job["recommendation"],
                        now,
                    )
                    for job in DEMO_JOBS
                ],
            )


def job_from_row(row: sqlite3.Row) -> dict:
    result = dict(row)
    result["skills"] = json.loads(result["skills"])
    return result
