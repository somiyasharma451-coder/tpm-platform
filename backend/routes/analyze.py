from __future__ import annotations

from fastapi import APIRouter

from backend.services.ai.decision_agent import DecisionAgent

router = APIRouter()


@router.post("/tradeoffs")
async def analyze_tradeoffs(context: dict[str, str]) -> dict[str, object]:
    options = DecisionAgent().generate_options(context.get("prompt", ""))
    return {"options": options}
