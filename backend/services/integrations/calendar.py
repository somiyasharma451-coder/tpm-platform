from __future__ import annotations


class CalendarClient:
    def fetch_milestones(self) -> list[dict[str, object]]:
        return [
            {
                "id": "milestone-1",
                "entity_type": "milestone",
                "event_type": "deadline",
                "program_id": "payments",
                "title": "Payments beta deadline",
                "days_until_due": 5,
                "completion_percent": 40,
            }
        ]
