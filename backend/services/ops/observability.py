from __future__ import annotations

import logging
from time import perf_counter

logger = logging.getLogger("tpm-platform")


def log_ingestion_latency(source: str, start_time: float) -> None:
    duration_ms = (perf_counter() - start_time) * 1000
    logger.info("ingestion_latency_ms source=%s value=%.2f", source, duration_ms)


def log_briefing_latency(start_time: float) -> None:
    duration_ms = (perf_counter() - start_time) * 1000
    logger.info("briefing_latency_ms value=%.2f", duration_ms)
