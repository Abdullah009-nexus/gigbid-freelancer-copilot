from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class Job(BaseModel):
    id: str
    title: str
    description: str
    skills: list[str]
    budget_min: int = Field(ge=0)
    budget_max: int = Field(ge=0)
    connects: int = Field(ge=0)
    client_name: str
    risk: Literal["low", "medium", "high"]
    fit_score: int = Field(ge=0, le=100)
    recommendation: Literal["bid", "review", "skip"]
    created_at: datetime


class ProposalCreate(BaseModel):
    job_id: str = Field(min_length=1, max_length=128)
    cover_letter: str = Field(min_length=20, max_length=10000)
    proposed_rate: int | None = Field(default=None, ge=1, le=100000)
    idempotency_key: str = Field(min_length=8, max_length=128)


class Proposal(BaseModel):
    id: str
    job_id: str
    job_title: str
    cover_letter: str
    proposed_rate: int | None
    status: Literal["drafted", "approved"]
    idempotency_key: str
    created_at: datetime
    updated_at: datetime


class Health(BaseModel):
    status: Literal["ok"]
    adapter: str
    mode: str
