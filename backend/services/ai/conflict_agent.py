from __future__ import annotations


class ConflictAgent:
    def extract_conflicts(self, transcript_items: list[dict[str, object]]) -> list[dict[str, str]]:
        # Phase 2 placeholder.
        return [
            {
                "title": "Timeline mismatch",
                "evidence": "Engineering said 5 weeks while Product stated 2 weeks.",
            }
        ] if transcript_items else []
