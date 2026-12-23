"""
Helpers for computing common time windows (today, last N days, last full
week, etc.) so CLI users don't always have to type explicit --start/--end.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta


def last_n_days(n: int, end: datetime | None = None) -> tuple[datetime, datetime]:
    """
    Return a window covering the last ``n`` days up to ``end``.

    Parameters
    ----------
    n : int
        Number of days to look back.
    end : datetime, optional
        Window end. Defaults to the current UTC time.

    Returns
    -------
    tuple of datetime
        ``(start, end)`` where ``start = end - n days``.
    """
    end = end or datetime.now(UTC)
    start = end - timedelta(days=n)

    return start, end


def today_window(now: datetime | None = None) -> tuple[datetime, datetime]:
    """
    Return the window for the calendar day containing ``now``.

    Parameters
    ----------
    now : datetime, optional
        Reference time. Defaults to the current UTC time.

    Returns
    -------
    tuple of datetime
        ``(start, end)``: midnight of that day and midnight of the next day.
    """
    now = now or datetime.now(UTC)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1)

    return start, end


def last_full_week(now: datetime | None = None) -> tuple[datetime, datetime]:
    """
    Return the most recent complete Monday-to-Monday week before ``now``.

    Parameters
    ----------
    now : datetime, optional
        Reference time. Defaults to the current UTC time.

    Returns
    -------
    tuple of datetime
        ``(start, end)``: Monday 00:00 of the previous week and Monday
        00:00 of the current week.
    """
    now = now or datetime.now(UTC)
    this_week_start = now.replace(
        hour=0, minute=0, second=0, microsecond=0
    ) - timedelta(days=now.weekday())
    start = this_week_start - timedelta(days=7)
    end = this_week_start

    return start, end
