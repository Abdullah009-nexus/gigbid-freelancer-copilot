from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Any
from uuid import uuid4

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations


mcp = FastMCP("gigbid-workspace")
_holds: dict[str, dict[str, Any]] = {}
_email_drafts: dict[str, dict[str, Any]] = {}


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def free_busy_slots(day: str, duration_minutes: int = 30) -> list[dict[str, str]]:
    """Return mock weekday interview slots; no calendar account is connected."""
    try:
        requested_day = date.fromisoformat(day)
    except ValueError as exc:
        raise ValueError("day must use YYYY-MM-DD format") from exc
    if not 15 <= duration_minutes <= 180:
        raise ValueError("duration_minutes must be between 15 and 180")
    if requested_day.weekday() >= 5:
        return []
    start = datetime.combine(requested_day, time(10, 0))
    return [
        {
            "start": (start + timedelta(hours=offset)).isoformat(),
            "end": (start + timedelta(hours=offset, minutes=duration_minutes)).isoformat(),
            "source": "local-demo",
        }
        for offset in (0, 2, 4)
    ]


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def create_tentative_interview_hold(
    start: str,
    end: str,
    idempotency_key: str,
    dry_run: bool = True,
) -> dict:
    """Preview or make a local tentative hold; it does not touch an external calendar."""
    if not idempotency_key.strip():
        raise ValueError("idempotency_key must not be empty")
    try:
        start_at = datetime.fromisoformat(start)
        end_at = datetime.fromisoformat(end)
    except ValueError as exc:
        raise ValueError("start and end must be ISO 8601 datetimes") from exc
    if start_at.tzinfo != end_at.tzinfo or end_at <= start_at:
        raise ValueError("end must be after start and use the same timezone as start")
    existing = _holds.get(idempotency_key)
    if existing:
        if existing["start"] != start_at.isoformat() or existing["end"] != end_at.isoformat():
            raise ValueError("idempotency_key was already used with a different hold")
        return existing
    result = {
        "id": str(uuid4()),
        "start": start_at.isoformat(),
        "end": end_at.isoformat(),
        "status": "preview" if dry_run else "tentative-local",
        "source": "local-demo",
    }
    if not dry_run:
        _holds[idempotency_key] = result
    return result


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def create_email_draft(
    recipient: str,
    subject: str,
    body: str,
    idempotency_key: str,
    dry_run: bool = True,
) -> dict:
    """Preview or save an in-memory email draft; it is never sent."""
    if not all(value.strip() for value in (recipient, subject, body, idempotency_key)):
        raise ValueError("recipient, subject, body, and idempotency_key must not be empty")
    existing = _email_drafts.get(idempotency_key)
    if existing:
        if (
            existing["recipient"] != recipient
            or existing["subject"] != subject
            or existing["body"] != body
        ):
            raise ValueError("idempotency_key was already used with a different draft")
        return existing
    result = {
        "id": str(uuid4()),
        "recipient": recipient,
        "subject": subject,
        "body": body,
        "status": "preview" if dry_run else "draft-local",
        "sent": False,
    }
    if not dry_run:
        _email_drafts[idempotency_key] = result
    return result


if __name__ == "__main__":
    mcp.run()
