from __future__ import annotations

from datetime import datetime, timezone


class BriefingAgent:
    model_provider = "vertex-ai-gemini"

    def generate(self, program_snapshots: list[dict[str, object]]) -> dict[str, str]:
        paragraphs: list[str] = []
        for snapshot in program_snapshots:
            program = str(snapshot.get("program", "Unknown Program"))
            status = str(snapshot.get("status", "at risk"))
            shipped = int(snapshot.get("shipped_yesterday", 0))
            blockers = int(snapshot.get("blockers", 0))
            risk = str(snapshot.get("risk", "needs review"))
            paragraphs.append(
                f"{program} is {status}. {shipped} items shipped yesterday, {blockers} active blockers, and {risk}."
            )

        return {
            "briefing_date": datetime.now(tz=timezone.utc).date().isoformat(),
            "generated_at": datetime.now(tz=timezone.utc).isoformat(),
            "model_provider": self.model_provider,
            "content": "\n\n".join(paragraphs) or "No active programs found.",
        }
