"""
Builds a concrete SQL string for a named template + time window + optional
extra filter predicates. Keep all string interpolation centralized here so
CLI, library callers, and tests all go through the same validated path.
"""

from __future__ import annotations

from datetime import datetime

from lakehouse_cli.athena_query_toolkit.queries.templates import (
    TEMPLATES,
    available_query_names,
)

_ALLOWED_IDENTIFIER_CHARS = set(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
)


def _validate_identifier(value: str, field_name: str) -> None:
    if not value or any(ch not in _ALLOWED_IDENTIFIER_CHARS for ch in value):
        raise ValueError(f"Invalid {field_name!r}: {value!r}")


def build_time_window_sql(
    query_name: str,
    database: str,
    time_column: str,
    start: str,
    end: str,
    extra_filters=None,
) -> str:
    """
    Render a named SQL template for the [start, end) time window.

    `start`/`end` must be ISO-8601-ish strings parseable by
    datetime.fromisoformat (e.g. "2026-09-01" or "2026-09-01T00:00:00").
    `extra_filters` are raw SQL predicate fragments (e.g. "region = 'us'")
    that get AND-ed onto the WHERE clause -- caller is responsible for only
    sourcing these from trusted config, not raw user text.
    """
    if query_name not in TEMPLATES:
        raise ValueError(
            f"Unknown query_name {query_name!r}. Available: {available_query_names()}"
        )

    _validate_identifier(database, "database")
    _validate_identifier(time_column, "time_column")

    start_dt = datetime.fromisoformat(start)
    end_dt = datetime.fromisoformat(end)
    if end_dt <= start_dt:
        raise ValueError(f"end ({end}) must be after start ({start})")

    extra_filters_sql = ""
    if extra_filters:
        joined = " AND ".join(extra_filters)
        extra_filters_sql = f"AND {joined}"

    template = TEMPLATES[query_name]
    return template.format(
        database=database,
        time_column=time_column,
        start=start_dt.isoformat(sep=" "),
        end=end_dt.isoformat(sep=" "),
        extra_filters_sql=extra_filters_sql,
    ).strip()
