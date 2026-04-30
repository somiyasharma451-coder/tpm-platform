from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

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
    github_client = GitHubClient()
    github_items = github_client.fetch_pr_activity()
    slack_items = SlackClient().fetch_signal_messages()
    milestones = CalendarClient().fetch_milestones()

    blockers = BlockerDetector().detect([*jira_items, *slack_items])
    stale_prs = [pr for pr in github_items if int(pr.get("hours_since_activity", 0)) > 48]
    stale_prs_24h = [pr for pr in github_items if int(pr.get("hours_since_activity", 0)) > 24]
    stale_prs_72h = [pr for pr in github_items if int(pr.get("hours_since_activity", 0)) > 72]
    open_prs = [pr for pr in github_items if str(pr.get("state", "")).lower() == "open"]
    merged_last_24h = [
        pr
        for pr in github_items
        if str(pr.get("state", "")).lower() == "merged"
        and isinstance(pr.get("event_ts"), datetime)
        and (datetime.now(tz=timezone.utc) - pr["event_ts"]).total_seconds() <= 24 * 3600
    ]
    waiting_review_prs = [pr for pr in open_prs if bool(pr.get("is_waiting_review"))]
    ci_failing_prs = [pr for pr in github_items if str(pr.get("ci_status", "")).lower() == "failing"]
    unreviewed_open_prs = [pr for pr in open_prs if int(pr.get("review_activity_count", 0)) == 0]
    reviewable_merged_prs = [
        pr
        for pr in github_items
        if str(pr.get("state", "")).lower() == "merged"
        and isinstance(pr.get("created_at"), datetime)
        and isinstance(pr.get("merged_at"), datetime)
    ]
    avg_review_time_hours = (
        round(
            sum((pr["merged_at"] - pr["created_at"]).total_seconds() / 3600 for pr in reviewable_merged_prs)
            / len(reviewable_merged_prs),
            2,
        )
        if reviewable_merged_prs
        else 0.0
    )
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
        "stale_prs_24h": len(stale_prs_24h),
        "stale_prs_72h": len(stale_prs_72h),
        "open_prs": len(open_prs),
        "merged_prs_24h": len(merged_last_24h),
        "prs_waiting_review": len(waiting_review_prs),
        "unreviewed_open_prs": len(unreviewed_open_prs),
        "avg_review_time_hours": avg_review_time_hours,
        "ci_failing_prs": len(ci_failing_prs),
        "milestones_at_risk": sum(
            1 for item in milestones if int(item.get("days_until_due", 999)) <= 7 and int(item.get("completion_percent", 100)) < 70
        ),
    }

    return DashboardSummary(generated_at=datetime.now(tz=timezone.utc), programs=programs, totals=totals)


@router.get("/debug-jira")
async def debug_jira() -> dict[str, object]:
    return JiraClient().debug_connection()


@router.get("/debug-github")
async def debug_github() -> dict[str, object]:
    return GitHubClient().debug_connection()


@router.get("/debug-env")
async def debug_env() -> dict[str, object]:
    """Safe diagnostics for local .env loading (does not print secrets)."""

    import os

    env_path = Path(__file__).resolve().parents[2] / ".env"
    file_exists = env_path.exists()

    parsed: dict[str, str] = {}
    parse_error = ""
    if file_exists:
        try:
            for raw_line in env_path.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip().strip("\r")
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                parsed[key.strip()] = value.strip().strip("\r").strip('"').strip("'")
        except OSError as exc:
            parse_error = str(exc)

    github_token_in_file = "GITHUB_TOKEN" in parsed
    github_repos_in_file = "GITHUB_REPOS" in parsed
    github_token_len_in_file = len(parsed.get("GITHUB_TOKEN", ""))
    github_repos_value_in_file = parsed.get("GITHUB_REPOS", "")

    return {
        "env_file_path": str(env_path),
        "env_file_exists": file_exists,
        "parse_error": parse_error,
        "github_token_defined_in_file": github_token_in_file,
        "github_token_len_in_file": github_token_len_in_file,
        "github_repos_defined_in_file": github_repos_in_file,
        "github_repos_value_in_file": github_repos_value_in_file,
        "process_github_token_len": len(os.getenv("GITHUB_TOKEN", "").strip()),
        "process_github_repos": os.getenv("GITHUB_REPOS", "").strip(),
    }
