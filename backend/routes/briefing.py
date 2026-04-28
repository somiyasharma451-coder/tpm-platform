from __future__ import annotations

from fastapi import APIRouter

from backend.models.schemas import BriefingResponse
from backend.services.ai.briefing_agent import BriefingAgent
from backend.services.integrations.fireflies import FirefliesClient
from backend.services.integrations.jira import JiraClient

router = APIRouter()


@router.get("/latest", response_model=BriefingResponse)
async def latest_briefing() -> BriefingResponse:
    jira_items = JiraClient().fetch_active_work()
    transcript_items = FirefliesClient().fetch_recent_transcripts()

    program_snapshots = [
        {
            "program": "Payments",
            "status": "at risk",
            "shipped_yesterday": 3,
            "blockers": sum(1 for item in jira_items if item.get("status") == "blocked"),
            "risk": "API dependency has had no movement in 4 days",
        },
        {
            "program": "Checkout",
            "status": "on track",
            "shipped_yesterday": 2,
            "blockers": 0,
            "risk": "meeting commitments mapped to active tickets",
        },
    ]

    if transcript_items:
        program_snapshots[0]["risk"] = "meeting notes indicate unresolved external dependency"

    payload = BriefingAgent().generate(program_snapshots)
    return BriefingResponse(**payload)
