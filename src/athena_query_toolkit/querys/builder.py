"""
Builds a concrete SQL string for a named template + time window + optional
extra filter predicates. Keep all string interpolation centralized here so
CLI, library callers, and tests all go through the same validated path.
"""

from __future__ import annotations

from datetime import datetime

from athena_query_toolkit.querys.templates import (
    TEMPLATES,
    available_query_names,
)

_ALLOWED_IDENTIFIER_CHARS = set(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
)


def _normalize_tables(table_name: list[str] | None) -> list[str]:
    if not table_name:
        return []
    tables: list[str] = (
        [table_name] if isinstance(table_name, str) else list(table_name)
    )
    for t in tables:
        _validate_identifier(t, "table_name")

    return tables


def _dtf(ts: datetime):
    return ts.strftime("%Y-%m-%d %H:%M:%S")


def _validate_identifier(value: str, field_name: str) -> None:
    if not value or any(ch not in _ALLOWED_IDENTIFIER_CHARS for ch in value):
        raise ValueError(f"Invalid {field_name!r}: {value!r}")


def build_time_window_sql(
    query_name: str,
    database: str,
    time_column: str,
    join_column: str,
    start: datetime,
    end: datetime,
    table_name: list[str] | None = None,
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

    join_column = join_column or time_column
    _validate_identifier(join_column, "join_column")

    tables = _normalize_tables(table_name)
    if query_name.endswith("_join") and len(tables) < 2:
        raise ValueError(f"{query_name!r} requires at least two tables")

    if end <= start:
        raise ValueError(f"end ({end}) must be after start ({start})")

    extra_filters_sql = f"AND {' AND '.join(extra_filters)}" if extra_filters else ""

    # join database and table name
    from_target = f"{database}.{tables[0]}" if tables else database
    joins_sql = "\n".join(
        f'\tJOIN {database}.{tbl} USING ("{join_column}")' for tbl in tables[1:]
    )

    template = TEMPLATES[query_name]
    return template.format(
        from_target=from_target,
        joins_sql=joins_sql,
        time_column=time_column,
        start=_dtf(start),
        end=_dtf(end),
        extra_filters_sql=extra_filters_sql,
    ).strip()
