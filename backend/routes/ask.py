from __future__ import annotations

from fastapi import APIRouter, Query

from backend.models.schemas import AskResponse

router = APIRouter()


@router.get("", response_model=AskResponse)
async def ask_question(question: str = Query(..., min_length=3)) -> AskResponse:
    normalized = question.lower()
    if "furthest behind" in normalized:
        answer = "Team A is furthest behind based on blocker count and stale PR age."
        sources = ["jira", "github", "slack"]
    elif "waiting for review" in normalized:
        answer = "There are 4 pull requests waiting for review right now."
        sources = ["github"]
    else:
        answer = "Current risk is highest for the payments milestone due in 5 days at 40% completion."
        sources = ["jira", "calendar", "fireflies"]

    return AskResponse(question=question, answer=answer, sources=sources)
