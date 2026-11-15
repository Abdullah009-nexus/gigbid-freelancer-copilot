from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PORTFOLIO_PATH = ROOT / "data" / "portfolio.json"
PACKAGED_PORTFOLIO_PATH = Path(__file__).with_name("portfolio.json")
mcp = FastMCP("gigbid-portfolio")


def _portfolio() -> dict[str, Any]:
    configured_path = Path(
        os.environ.get(
            "GIGBID_PORTFOLIO_PATH",
            str(
                DEFAULT_PORTFOLIO_PATH
                if DEFAULT_PORTFOLIO_PATH.exists()
                else PACKAGED_PORTFOLIO_PATH
            ),
        )
    )
    with configured_path.open(encoding="utf-8") as file:
        payload = json.load(file)
    if not isinstance(payload, dict) or not isinstance(payload.get("case_studies"), list):
        raise ValueError("Portfolio data must contain a case_studies array")
    return payload


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def search_evidence(requirement: str, k: int = 5, filters: dict[str, str] | None = None) -> list[dict]:
    """Find verified portfolio evidence relevant to a job requirement."""
    if not requirement.strip():
        raise ValueError("requirement must not be empty")
    if not 1 <= k <= 20:
        raise ValueError("k must be between 1 and 20")
    normalized_filters = filters or {}
    terms = set(requirement.casefold().split())
    matches: list[tuple[int, dict]] = []
    for item in _portfolio()["case_studies"]:
        if not isinstance(item, dict):
            continue
        if any(str(item.get(key, "")).casefold() != value.casefold() for key, value in normalized_filters.items()):
            continue
        searchable = " ".join(
            [str(item.get("title", "")), str(item.get("summary", ""))]
            + [str(value) for value in item.get("skills", [])]
        ).casefold()
        score = sum(term in searchable for term in terms)
        if score:
            matches.append((score, item))
    matches.sort(key=lambda result: result[0], reverse=True)
    return [item for _, item in matches[:k]]


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def get_case_study(case_id: str) -> dict:
    """Get one verified portfolio case study by its local id."""
    for item in _portfolio()["case_studies"]:
        if item.get("id") == case_id:
            return item
    raise ValueError(f"Case study not found: {case_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def list_skills() -> list[str]:
    """List skills explicitly recorded in the freelancer's portfolio."""
    skills = _portfolio().get("skills", [])
    if not isinstance(skills, list) or not all(isinstance(skill, str) for skill in skills):
        raise ValueError("Portfolio skills must be a list of strings")
    return skills


@mcp.resource("portfolio://case/{case_id}")
def case_resource(case_id: str) -> str:
    """Read a case study as a JSON resource."""
    return json.dumps(get_case_study(case_id), ensure_ascii=False)


@mcp.resource("portfolio://proposal/{proposal_id}")
def proposal_resource(proposal_id: str) -> str:
    """Read a locally saved proposal draft as a JSON resource."""
    from apps.api.db import connection, initialize_db

    initialize_db()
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
        raise ValueError(f"Proposal not found: {proposal_id}")
    return json.dumps(dict(row), ensure_ascii=False)


@mcp.prompt()
def answer_screening_question(question: str) -> str:
    """Prepare a grounded answer to a client screening question."""
    return (
        "Answer the screening question using only verified portfolio evidence. "
        "Do not invent experience or outcomes. If evidence is missing, say what information "
        f"is needed.\n\nQuestion: {question}"
    )


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
