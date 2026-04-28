from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ReplayRequest:
    source: str
    start_date: str
    end_date: str


class ReplayManager:
    def queue_backfill(self, request: ReplayRequest) -> dict[str, str]:
        # Placeholder for Cloud Tasks enqueue behavior.
        return {
            "status": "queued",
            "source": request.source,
            "range": f"{request.start_date}:{request.end_date}",
        }
