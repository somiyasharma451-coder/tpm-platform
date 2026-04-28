from __future__ import annotations

from collections.abc import Iterable

from backend.models.schemas import NormalizedEvent


class BigQueryWriter:
    """Simple writer abstraction to keep route code clean."""

    def __init__(self, table: str = "tpm_platform.events") -> None:
        self.table = table

    def serialize(self, event: NormalizedEvent) -> dict[str, object]:
        return {
            "source": event.source.value,
            "entity_type": event.entity_type,
            "entity_id": event.entity_id,
            "event_type": event.event_type,
            "event_ts": event.event_ts.isoformat(),
            "program_id": event.program_id,
            "team_id": event.team_id,
            "payload": event.payload,
        }

    def write_events(self, events: Iterable[NormalizedEvent]) -> list[dict[str, object]]:
        # Stubbed return enables local development before cloud wiring.
        return [self.serialize(event) for event in events]
