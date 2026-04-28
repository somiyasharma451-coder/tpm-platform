from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from backend.models.schemas import NormalizedEvent, Source
from backend.services.pipeline.bigquery_writer import BigQueryWriter


class IngestionPipeline:
    def __init__(self) -> None:
        self.writer = BigQueryWriter()

    def normalize(self, source: Source, payload: dict[str, Any]) -> NormalizedEvent:
        return NormalizedEvent(
            source=source,
            entity_type=payload.get("entity_type", "unknown"),
            entity_id=str(payload.get("id", payload.get("entity_id", "unknown"))),
            event_type=payload.get("event_type", "updated"),
            event_ts=payload.get("event_ts", datetime.now(tz=timezone.utc)),
            payload=payload,
            program_id=payload.get("program_id"),
            team_id=payload.get("team_id"),
        )

    def ingest(self, source: Source, payloads: list[dict[str, Any]]) -> list[dict[str, object]]:
        normalized = [self.normalize(source, payload) for payload in payloads]
        return self.writer.write_events(normalized)
