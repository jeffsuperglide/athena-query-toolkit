"""
Helpers for computing common time windows (today, last N days, last full
week, etc.) so CLI users don't always have to type explicit --start/--end.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta


def last_n_days(n: int, end: datetime | None = None) -> tuple[str, str]:
    """Return (start_iso, end_iso) covering the last n days up to `end`."""
    end = end or datetime.now(UTC)
    start = end - timedelta(days=n)

    return start.isoformat(timespec="seconds"), end.isoformat(timespec="seconds")


def today_window(now: datetime | None = None) -> tuple[str, str]:
    now = now or datetime.now(UTC)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1)

    return start.isoformat(timespec="seconds"), end.isoformat(timespec="seconds")


def last_full_week(now: datetime | None = None) -> tuple[str, str]:
    now = now or datetime.now(UTC)
    this_week_start = now.replace(
        hour=0, minute=0, second=0, microsecond=0
    ) - timedelta(days=now.weekday())
    start = this_week_start - timedelta(days=7)
    end = this_week_start

    return start.isoformat(timespec="seconds"), end.isoformat(timespec="seconds")
