from __future__ import annotations


class SlackClient:
    def fetch_signal_messages(self) -> list[dict[str, object]]:
        return [
            {
                "id": "slack-1",
                "entity_type": "message",
                "event_type": "posted",
                "team_id": "team-a",
                "program_id": "payments",
                "text": "We are blocked by API access from platform team.",
            }
        ]

    def send_blocker_alert(self, message: str) -> dict[str, str]:
        # TODO: replace with real Slack Bolt / chat.postMessage implementation.
        return {"status": "sent", "message": message}
