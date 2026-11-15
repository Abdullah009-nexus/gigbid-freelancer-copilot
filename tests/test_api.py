from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("GIGBID_DB_PATH", str(tmp_path / "gigbid-test.db"))
    with TestClient(app) as test_client:
        yield test_client


def test_health_and_seeded_jobs(client: TestClient):
    health = client.get("/api/health")
    jobs = client.get("/api/jobs")

    assert health.status_code == 200
    assert health.json()["mode"] == "local-demo"
    assert len(jobs.json()) == 5
    assert all(job["id"] and job["skills"] for job in jobs.json())


def test_job_filters_and_missing_job(client: TestClient):
    filtered = client.get("/api/jobs", params={"recommendation": "bid"})

    assert filtered.status_code == 200
    assert filtered.json()
    assert all(job["recommendation"] == "bid" for job in filtered.json())
    assert client.get("/api/jobs/not-a-job").status_code == 404


def test_template_is_based_on_job_and_draft_is_idempotent(client: TestClient):
    template = client.post("/api/jobs/job-001/draft")
    assert template.status_code == 200
    payload = template.json()
    assert "booking dashboard" in payload["cover_letter"]
    assert "React" in payload["cover_letter"]

    first = client.post("/api/proposals", json=payload)
    retry = client.post("/api/proposals", json=payload)
    assert first.status_code == 201
    assert retry.status_code == 201
    assert first.json()["id"] == retry.json()["id"]
    assert len(client.get("/api/proposals").json()) == 1


def test_idempotency_key_cannot_be_reused_for_different_content(client: TestClient):
    payload = {
        "job_id": "job-001",
        "cover_letter": "I am interested in discussing this booking dashboard project.",
        "proposed_rate": 1200,
        "idempotency_key": "proposal-key-123",
    }
    assert client.post("/api/proposals", json=payload).status_code == 201

    changed = {**payload, "cover_letter": "I would like to discuss this dashboard project further."}
    response = client.post("/api/proposals", json=changed)
    assert response.status_code == 409


def test_approval_is_local_and_repeatable(client: TestClient):
    payload = {
        "job_id": "job-001",
        "cover_letter": "I am interested in discussing this booking dashboard project.",
        "proposed_rate": 1200,
        "idempotency_key": "approve-key-123",
    }
    proposal = client.post("/api/proposals", json=payload).json()

    first = client.post(f"/api/proposals/{proposal['id']}/approve")
    second = client.post(f"/api/proposals/{proposal['id']}/approve")
    missing = client.post("/api/proposals/not-a-proposal/approve")

    assert first.status_code == second.status_code == 200
    assert first.json()["status"] == second.json()["status"] == "approved"
    assert "sent" not in first.json()
    assert missing.status_code == 404


def test_invalid_proposal_is_rejected(client: TestClient):
    response = client.post(
        "/api/proposals",
        json={
            "job_id": "job-001",
            "cover_letter": "too short",
            "idempotency_key": "invalid-key-123",
        },
    )
    assert response.status_code == 422
