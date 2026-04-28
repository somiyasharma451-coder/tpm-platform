from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Source(str, Enum):
    jira = "jira"
    github = "github"
    fireflies = "fireflies"
    slack = "slack"
    calendar = "calendar"


class NormalizedEvent(BaseModel):
    source: Source
    entity_type: str
    entity_id: str
    event_type: str
    event_ts: datetime
    payload: dict[str, Any] = Field(default_factory=dict)
    program_id: str | None = None
    team_id: str | None = None


class ProgramHealth(BaseModel):
    program_id: str
    program_name: str
    status: str
    completed_tasks: int
    total_tasks: int
    blocked_items: int
    velocity: float


class DashboardSummary(BaseModel):
    generated_at: datetime
    programs: list[ProgramHealth]
    totals: dict[str, int]


class BriefingResponse(BaseModel):
    briefing_date: str
    generated_at: datetime
    model_provider: str
    content: str


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[str]
