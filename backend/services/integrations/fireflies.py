from __future__ import annotations

from datetime import datetime, timezone


class FirefliesClient:
    def fetch_recent_transcripts(self) -> list[dict[str, object]]:
        # TODO: replace with Fireflies REST API call.
        return [
            {
                "id": "meeting-1",
                "entity_type": "transcript",
                "event_type": "meeting_completed",
                "event_ts": datetime.now(tz=timezone.utc),
                "program_id": "payments",
                "team_id": "team-a",
                "summary": "Discussed payments dependency and timeline risks.",
                "action_items": [
                    {"owner": "Alice", "task": "Confirm API contract", "due": "2026-04-28"}
                ],
            }
        ]
