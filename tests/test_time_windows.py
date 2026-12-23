from datetime import datetime

from athena_query_toolkit.utils.time_windows import (
    last_full_week,
    last_n_days,
    today_window,
)


def test_last_n_days():
    end = datetime(2026, 9, 18, 8, 0, 0)
    start, end_iso = last_n_days(7, end=end)
    assert start == datetime.strptime("2026-09-11T08:00:00", "%Y-%m-%dT%H:%M:%S")
    assert end_iso == datetime.strptime("2026-09-18T08:00:00", "%Y-%m-%dT%H:%M:%S")


def test_today_window():
    now = datetime(2026, 9, 18, 14, 30, 0)
    start, end = today_window(now=now)
    assert start == datetime.strptime("2026-09-18T00:00:00", "%Y-%m-%dT%H:%M:%S")
    assert end == datetime.strptime("2026-09-19T00:00:00", "%Y-%m-%dT%H:%M:%S")


def test_last_full_week():
    now = datetime(2026, 9, 18, 12, 0, 0)  # Friday
    start, end = last_full_week(now=now)
    assert start < end
