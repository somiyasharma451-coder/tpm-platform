from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone

from fastapi import APIRouter

from backend.models.schemas import DashboardSummary, ProgramHealth
from backend.services.ai.blocker_detector import BlockerDetector
from backend.services.integrations.calendar import CalendarClient
from backend.services.integrations.github import GitHubClient
from backend.services.integrations.jira import JiraClient
from backend.services.integrations.slack import SlackClient

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
async def dashboard_summary() -> DashboardSummary:
    jira_items = JiraClient().fetch_active_work()
    github_items = GitHubClient().fetch_pr_activity()
    slack_items = SlackClient().fetch_signal_messages()
    milestones = CalendarClient().fetch_milestones()

    blockers = BlockerDetector().detect([*jira_items, *slack_items])
    stale_prs = [pr for pr in github_items if int(pr.get("hours_since_activity", 0)) > 48]
    now = datetime.now(tz=timezone.utc)

    program_buckets: dict[str, list[dict[str, object]]] = defaultdict(list)
    for item in jira_items:
        program_buckets[str(item.get("program_id", "unknown"))].append(item)

    programs: list[ProgramHealth] = []
    for program_id, items in program_buckets.items():
        total_count = len(items)
        completed_count = sum(1 for item in items if bool(item.get("is_done")))
        blocked_count = sum(1 for item in items if bool(item.get("is_blocked")))
        completion_ratio = (completed_count / total_count) if total_count else 0.0

        if blocked_count > 0:
            status = "blocked"
        elif completion_ratio < 0.5:
            status = "at_risk"
        else:
            status = "on_track"

        programs.append(
            ProgramHealth(
                program_id=program_id,
                program_name=program_id.upper(),
                status=status,
                completed_tasks=completed_count,
                total_tasks=total_count,
                blocked_items=blocked_count,
                velocity=round(completion_ratio, 2),
            )
        )

    completed_today = sum(
        1
        for item in jira_items
        if bool(item.get("is_done"))
        and isinstance(item.get("event_ts"), datetime)
        and item["event_ts"].date() == now.date()
    )
    overdue_count = sum(1 for item in jira_items if bool(item.get("is_overdue")))

    totals = {
        "total_tasks": len(jira_items),
        "completed_today": completed_today,
        "overdue": overdue_count,
        "blocked": len(blockers),
        "stale_prs": len(stale_prs),
        "milestones_at_risk": sum(
            1 for item in milestones if int(item.get("days_until_due", 999)) <= 7 and int(item.get("completion_percent", 100)) < 70
        ),
    }

    return DashboardSummary(generated_at=datetime.now(tz=timezone.utc), programs=programs, totals=totals)


@router.get("/debug-jira")
async def debug_jira() -> dict[str, object]:
    return JiraClient().debug_connection()
