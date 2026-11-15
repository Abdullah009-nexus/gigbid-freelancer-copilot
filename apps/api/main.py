from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from apps.api.db import connection, initialize_db, job_from_row
from apps.api.schemas import Health, Job, Proposal, ProposalCreate


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_db()
    yield


app = FastAPI(
    title="GigBid API",
    description="Local-first job discovery and proposal drafting API. It does not submit proposals.",
    version="0.1.0",
    lifespan=lifespan,
)

origins = [
    origin.strip()
    for origin in os.getenv("GIGBID_CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/api/health", response_model=Health)
def health() -> Health:
    return Health(status="ok", adapter="demo", mode="local-demo")


@app.get("/api/jobs", response_model=list[Job])
def list_jobs(
    query: str | None = Query(default=None, max_length=200),
    recommendation: str | None = Query(default=None, pattern="^(bid|review|skip)$"),
    sort: str = Query(default="fit", pattern="^(fit|budget|recent)$"),
) -> list[Job]:
    clauses: list[str] = []
    params: list[str] = []
    if query:
        clauses.append("(title LIKE ? OR description LIKE ? OR skills LIKE ?)")
        needle = f"%{query}%"
        params.extend([needle, needle, needle])
    if recommendation:
        clauses.append("recommendation = ?")
        params.append(recommendation)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    order_by = {
        "fit": "fit_score DESC",
        "budget": "budget_max DESC",
        "recent": "created_at DESC",
    }[sort]
    with connection() as conn:
        rows = conn.execute(f"SELECT * FROM jobs {where} ORDER BY {order_by}", params).fetchall()
    return [Job.model_validate(job_from_row(row)) for row in rows]


@app.get("/api/jobs/{job_id}", response_model=Job)
def get_job(job_id: str) -> Job:
    with connection() as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return Job.model_validate(job_from_row(row))


@app.post("/api/jobs/{job_id}/draft", response_model=ProposalCreate)
def draft_template(job_id: str) -> ProposalCreate:
    with connection() as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Job not found")
    job = job_from_row(row)
    skill_list = ", ".join(job["skills"])
    letter = (
        f"Hello {job['client_name']},\n\n"
        f"I'm interested in your project, “{job['title']}.” Your brief highlights "
        f"{skill_list}; I would start by confirming the requirements and agreeing on a small, "
        "reviewable first milestone.\n\n"
        "Could you share any existing design or technical constraints that should guide the work?\n\n"
        "Best,\n[Your name]"
    )
    return ProposalCreate(
        job_id=job_id,
        cover_letter=letter,
        idempotency_key=f"draft-{uuid.uuid4()}",
    )


def _proposal_from_row(row: sqlite3.Row) -> Proposal:
    return Proposal(
        id=row["id"],
        job_id=row["job_id"],
        job_title=row["job_title"],
        cover_letter=row["cover_letter"],
        proposed_rate=row["proposed_rate"],
        status=row["status"],
        idempotency_key=row["idempotency_key"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


@app.get("/api/proposals", response_model=list[Proposal])
def list_proposals() -> list[Proposal]:
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT p.*, j.title AS job_title
            FROM proposals p JOIN jobs j ON j.id = p.job_id
            ORDER BY p.created_at DESC
            """
        ).fetchall()
    return [_proposal_from_row(row) for row in rows]


@app.post("/api/proposals", response_model=Proposal, status_code=201)
def create_proposal(payload: ProposalCreate) -> Proposal:
    now = datetime.now(timezone.utc).isoformat()
    canonical = json.dumps(
        {
            "job_id": payload.job_id,
            "cover_letter": payload.cover_letter,
            "proposed_rate": payload.proposed_rate,
        },
        sort_keys=True,
    )
    request_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    with connection() as conn:
        job = conn.execute("SELECT id, title FROM jobs WHERE id = ?", (payload.job_id,)).fetchone()
        if job is None:
            raise HTTPException(status_code=404, detail="Job not found")
        existing = conn.execute(
            """
            SELECT p.*, j.title AS job_title
            FROM proposals p JOIN jobs j ON j.id = p.job_id
            WHERE p.idempotency_key = ?
            """,
            (payload.idempotency_key,),
        ).fetchone()
        if existing:
            if existing["request_hash"] != request_hash:
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency key was already used with a different proposal payload",
                )
            return _proposal_from_row(existing)
        proposal_id = str(uuid.uuid4())
        try:
            conn.execute(
                """
                INSERT INTO proposals (
                    id, job_id, cover_letter, proposed_rate, status, idempotency_key,
                    request_hash, created_at, updated_at
                ) VALUES (?, ?, ?, ?, 'drafted', ?, ?, ?, ?)
                """,
                (
                    proposal_id,
                    payload.job_id,
                    payload.cover_letter,
                    payload.proposed_rate,
                    payload.idempotency_key,
                    request_hash,
                    now,
                    now,
                ),
            )
        except sqlite3.IntegrityError as exc:
            raise HTTPException(status_code=409, detail="Proposal could not be saved") from exc
        created = conn.execute(
            """
            SELECT p.*, j.title AS job_title
            FROM proposals p JOIN jobs j ON j.id = p.job_id WHERE p.id = ?
            """,
            (proposal_id,),
        ).fetchone()
    return _proposal_from_row(created)


@app.post("/api/proposals/{proposal_id}/approve", response_model=Proposal)
def approve_proposal(proposal_id: str) -> Proposal:
    now = datetime.now(timezone.utc).isoformat()
    with connection() as conn:
        row = conn.execute(
            """
            SELECT p.*, j.title AS job_title
            FROM proposals p JOIN jobs j ON j.id = p.job_id
            WHERE p.id = ?
            """,
            (proposal_id,),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Proposal not found")
        if row["status"] == "drafted":
            conn.execute(
                "UPDATE proposals SET status = 'approved', updated_at = ? WHERE id = ?",
                (now, proposal_id),
            )
            row = conn.execute(
                """
                SELECT p.*, j.title AS job_title
                FROM proposals p JOIN jobs j ON j.id = p.job_id
                WHERE p.id = ?
                """,
                (proposal_id,),
            ).fetchone()
    return _proposal_from_row(row)
