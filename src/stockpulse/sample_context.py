"""Honest labels for StockPulse's deliberately bounded samples."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo


SESSION_TIMEZONE = ZoneInfo("America/New_York")


def sample_adequacy(analyzed_count: int) -> dict[str, Any]:
    """Describe sample completeness without claiming statistical confidence."""

    count = max(int(analyzed_count), 0)
    if count == 0:
        key, label = "no_data", "No data"
    elif count < 5:
        key, label = "insufficient", "Insufficient sample"
    elif count < 10:
        key, label = "limited", "Limited sample"
    else:
        key, label = "full_daily_bounded", "Full daily bounded sample"
    return {"key": key, "label": label, "analyzed_count": count}


def collection_session(started_at: str | datetime | None) -> str | None:
    """Map a run timestamp to the approved morning/evening Eastern window."""

    if started_at is None:
        return None
    try:
        value = (
            started_at
            if isinstance(started_at, datetime)
            else datetime.fromisoformat(str(started_at).replace("Z", "+00:00"))
        )
        if value.tzinfo is None:
            value = value.replace(tzinfo=ZoneInfo("UTC"))
        eastern = value.astimezone(SESSION_TIMEZONE)
    except (TypeError, ValueError):
        return None
    return "morning" if eastern.hour < 14 else "evening"


def enrich_metric(metric: dict[str, Any]) -> dict[str, Any]:
    enriched = dict(metric)
    enriched["sample_adequacy"] = sample_adequacy(
        int(enriched.get("analyzed_count") or 0)
    )
    return enriched


def enrich_run(run: dict[str, Any]) -> dict[str, Any]:
    enriched = dict(run)
    enriched["collection_session"] = collection_session(enriched.get("started_at"))
    return enriched
