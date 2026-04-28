from __future__ import annotations

from datetime import datetime, timedelta, timezone


class GitHubClient:
    def fetch_pr_activity(self) -> list[dict[str, object]]:
        now = datetime.now(tz=timezone.utc)
        return [
            {
                "id": "pr-912",
                "entity_type": "pull_request",
                "event_type": "opened",
                "event_ts": now,
                "program_id": "payments",
                "team_id": "team-a",
                "state": "open",
                "hours_since_activity": 60,
                "ci_status": "failing",
            },
            {
                "id": "pr-913",
                "entity_type": "pull_request",
                "event_type": "merged",
                "event_ts": now - timedelta(hours=3),
                "program_id": "checkout",
                "team_id": "team-b",
                "state": "merged",
                "hours_since_activity": 0,
                "ci_status": "passing",
            },
        ]
