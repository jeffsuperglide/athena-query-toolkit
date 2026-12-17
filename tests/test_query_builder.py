import pytest

from athena_query_toolkit.querys.builder import build_time_window_sql


def test_build_time_window_sql_basic():
    sql = build_time_window_sql(
        query_name="daily_events",
        database="analytics",
        time_column="event_ts",
        start="2026-09-01",
        end="2026-09-15",
    )
    assert "analytics.events" in sql
    assert "event_ts" in sql
    assert "2026-09-01" in sql
    assert "2026-09-15" in sql


def test_build_time_window_sql_with_extra_filters():
    sql = build_time_window_sql(
        query_name="hourly_metrics",
        database="analytics",
        time_column="event_ts",
        start="2026-09-01",
        end="2026-09-02",
        extra_filters=["region = 'us'", "status = 'active'"],
    )
    assert "AND region = 'us' AND status = 'active'" in sql


def test_build_time_window_sql_rejects_bad_end():
    # start time > end time
    with pytest.raises(ValueError):
        build_time_window_sql(
            query_name="daily_events",
            database="analytics",
            time_column="event_ts",
            start="2026-09-15",
            end="2026-09-01",
        )


def test_build_time_window_sql_rejects_unknown_query():
    with pytest.raises(ValueError):
        build_time_window_sql(
            query_name="not_a_real_query",
            database="analytics",
            time_column="event_ts",
            start="2026-09-01",
            end="2026-09-02",
        )


def test_build_time_window_sql_rejects_bad_identifier():
    with pytest.raises(ValueError):
        build_time_window_sql(
            query_name="daily_events",
            database="analytics; DROP TABLE x",
            time_column="event_ts",
            start="2026-09-01",
            end="2026-09-02",
        )
