from __future__ import annotations

from collections.abc import Iterable


BLOCKER_KEYWORDS = ("blocked", "waiting on", "can't proceed", "stuck")


class BlockerDetector:
    def detect(self, records: Iterable[dict[str, object]]) -> list[dict[str, object]]:
        blockers: list[dict[str, object]] = []
        for record in records:
            status = str(record.get("status", "")).lower()
            text_blob = str(record.get("text", "")).lower()
            if status == "blocked" or any(keyword in text_blob for keyword in BLOCKER_KEYWORDS):
                blockers.append(record)
        return blockers
