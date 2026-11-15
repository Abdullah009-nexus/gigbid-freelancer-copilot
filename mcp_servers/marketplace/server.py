from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from apps.api.db import connection, initialize_db, job_from_row
from apps.api.main import create_proposal
from apps.api.schemas import ProposalCreate
from mcp_servers.marketplace.adapters.gigsim import GigSimAdapter


mcp = FastMCP("gigbid-marketplace")
DEMO_CONNECTS_BALANCE = 42


def _demo_jobs(query: str = "", limit: int = 20) -> list[dict]:
    if not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")
    initialize_db()
    with connection() as conn:
        rows = conn.execute(
            "SELECT * FROM jobs ORDER BY fit_score DESC"
        ).fetchall()
    jobs = [job_from_row(row) for row in rows]
    if query.strip():
        needle = query.casefold()
        jobs = [
            job
            for job in jobs
            if needle in job["title"].casefold()
            or needle in job["description"].casefold()
            or any(needle in skill.casefold() for skill in job["skills"])
        ]
    return jobs[:limit]


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def search_jobs(query: str = "", limit: int = 20) -> list[dict]:
    """Search fictional local demo listings; this does not query a live marketplace."""
    return _demo_jobs(query, limit)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def get_job(job_id: str) -> dict:
    """Get a fictional local demo listing by id."""
    for job in _demo_jobs(limit=50):
        if job["id"] == job_id:
            return job
    raise ValueError(f"Job not found: {job_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def get_client_history(client_name: str) -> list[dict]:
    """Return no history for demo clients; no live client history is available."""
    if not client_name.strip():
        raise ValueError("client_name must not be empty")
    return []


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def get_connects_balance() -> dict[str, Any]:
    """Return the fictional demo balance, not an account balance."""
    return {"balance": DEMO_CONNECTS_BALANCE, "source": "local-demo"}


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def list_messages(client_name: str = "") -> list[dict]:
    """List local demo messages; this demo has no message history."""
    return []


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def create_proposal_draft(
    job_id: str,
    cover_letter: str,
    idempotency_key: str,
    proposed_rate: int | None = None,
    dry_run: bool = True,
) -> dict:
    """Preview or save a local proposal draft. It never submits to a marketplace."""
    payload = ProposalCreate(
        job_id=job_id,
        cover_letter=cover_letter,
        proposed_rate=proposed_rate,
        idempotency_key=idempotency_key,
    )
    job = get_job(job_id)
    preview = {
        "job_id": job_id,
        "cover_letter": payload.cover_letter,
        "proposed_rate": payload.proposed_rate,
        "connects_cost": job["connects"],
        "dry_run": dry_run,
        "submission_enabled": False,
    }
    if dry_run:
        return {"preview": preview}
    proposal = create_proposal(payload)
    return {"proposal": proposal.model_dump(mode="json"), "submission_enabled": False}


def _require_live_marketplace() -> None:
    adapter = GigSimAdapter()
    adapter.require_configured()
    raise RuntimeError(
        "Live marketplace writes are disabled until the supplied GigSim API contract, "
        "authentication, and user-approval workflow are implemented."
    )


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def submit_proposal(proposal_id: str, idempotency_key: str, dry_run: bool = True) -> dict:
    """Preview a submission or fail closed; live submission is not enabled."""
    if not proposal_id.strip() or not idempotency_key.strip():
        raise ValueError("proposal_id and idempotency_key must not be empty")
    if dry_run:
        return {
            "proposal_id": proposal_id,
            "idempotency_key": idempotency_key,
            "dry_run": True,
            "submission_enabled": False,
        }
    _require_live_marketplace()


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def send_message(client_name: str, message: str, idempotency_key: str, dry_run: bool = True) -> dict:
    """Preview a message or fail closed; live messaging is not enabled."""
    if not client_name.strip() or not message.strip() or not idempotency_key.strip():
        raise ValueError("client_name, message, and idempotency_key must not be empty")
    if dry_run:
        return {
            "client_name": client_name,
            "message": message,
            "idempotency_key": idempotency_key,
            "dry_run": True,
            "sending_enabled": False,
        }
    _require_live_marketplace()


if __name__ == "__main__":
    mcp.run()
