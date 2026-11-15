from __future__ import annotations

from datetime import date, timedelta

import pytest

from mcp_servers.marketplace.server import (
    create_proposal_draft,
    get_job,
    search_jobs,
    send_message,
    submit_proposal,
)
from mcp_servers.portfolio.server import list_skills, search_evidence
from mcp_servers.workspace.server import (
    create_email_draft,
    create_tentative_interview_hold,
    free_busy_slots,
)


def test_portfolio_does_not_invent_evidence():
    assert list_skills() == []
    assert search_evidence("Python project", k=5) == []


def test_demo_marketplace_reads_and_draft_preview(tmp_path, monkeypatch):
    monkeypatch.setenv("GIGBID_DB_PATH", str(tmp_path / "gigbid-preview-test.db"))
    jobs = search_jobs("booking")
    assert len(jobs) == 1
    assert get_job(jobs[0]["id"])["title"] == jobs[0]["title"]

    preview = create_proposal_draft(
        job_id=jobs[0]["id"],
        cover_letter="I am interested in discussing this booking dashboard project.",
        idempotency_key="preview-key-001",
    )
    assert preview["preview"]["dry_run"] is True
    assert preview["preview"]["submission_enabled"] is False


def test_marketplace_tool_can_persist_a_local_draft_once(tmp_path, monkeypatch):
    monkeypatch.setenv("GIGBID_DB_PATH", str(tmp_path / "gigbid-mcp-test.db"))
    job = search_jobs("booking")[0]
    arguments = {
        "job_id": job["id"],
        "cover_letter": "I am interested in discussing this booking dashboard project.",
        "idempotency_key": "local-draft-key-01",
        "dry_run": False,
    }

    first = create_proposal_draft(**arguments)
    retry = create_proposal_draft(**arguments)

    assert first["proposal"]["id"] == retry["proposal"]["id"]
    assert first["submission_enabled"] is False


def test_external_marketplace_writes_fail_closed():
    assert submit_proposal("proposal-001", "submit-key-001")["submission_enabled"] is False
    assert send_message(
        "Northstar Studio",
        "Hello.",
        "message-key-001",
    )["sending_enabled"] is False
    with pytest.raises(RuntimeError, match="disabled|not configured"):
        submit_proposal("proposal-001", "submit-key-001", dry_run=False)
    with pytest.raises(RuntimeError, match="disabled|not configured"):
        send_message("Northstar Studio", "Hello.", "message-key-001", dry_run=False)


def test_workspace_mock_tools_validate_and_are_idempotent():
    weekday = date.today()
    while weekday.weekday() >= 5:
        weekday += timedelta(days=1)
    slots = free_busy_slots(weekday.isoformat())
    assert len(slots) == 3
    with pytest.raises(ValueError):
        free_busy_slots("not-a-date")

    first = create_tentative_interview_hold(
        "2026-11-16T10:00:00+05:00",
        "2026-11-16T10:30:00+05:00",
        "hold-idempotency-001",
        dry_run=False,
    )
    second = create_tentative_interview_hold(
        "2026-11-16T10:00:00+05:00",
        "2026-11-16T10:30:00+05:00",
        "hold-idempotency-001",
        dry_run=False,
    )
    assert first["id"] == second["id"]
    with pytest.raises(ValueError, match="different hold"):
        create_tentative_interview_hold(
            "2026-11-16T11:00:00+05:00",
            "2026-11-16T11:30:00+05:00",
            "hold-idempotency-001",
            dry_run=False,
        )

    draft = create_email_draft(
        "client@example.test",
        "Interview",
        "Thank you for the invitation.",
        "email-idempotency-001",
        dry_run=False,
    )
    assert draft["sent"] is False
    with pytest.raises(ValueError, match="different draft"):
        create_email_draft(
            "client@example.test",
            "Changed subject",
            "Thank you for the invitation.",
            "email-idempotency-001",
            dry_run=False,
        )
