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
    """
    Normalize and validate table names.

    Parameters
    ----------
    table_name : list of str or str, optional
        One table name or a list of them.

    Returns
    -------
    list of str
        Validated table names; empty if none were given.

    Raises
    ------
    ValueError
        If any name contains characters other than letters, digits or
        underscore.
    """
    if not table_name:
        return []
    tables: list[str] = (
        [table_name] if isinstance(table_name, str) else list(table_name)
    )
    for t in tables:
        _validate_identifier(t, "table_name")

    return tables


def _dtf(ts: datetime):
    """
    Format a datetime for a SQL ``TIMESTAMP`` literal.

    Parameters
    ----------
    ts : datetime
        Timestamp to format.

    Returns
    -------
    str
        ``YYYY-MM-DD HH:MM:SS``. Time zone and sub-second parts are dropped.
    """
    return ts.strftime("%Y-%m-%d %H:%M:%S")


def _validate_identifier(value: str, field_name: str) -> None:
    """
    Ensure a value is safe to interpolate as a SQL identifier.

    Parameters
    ----------
    value : str
        Identifier to check. Only letters, digits and underscore are allowed.
    field_name : str
        Name used in the error message.

    Raises
    ------
    ValueError
        If ``value`` is empty or contains a disallowed character.
    """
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
    Render a named SQL template for the ``[start, end)`` time window.

    Parameters
    ----------
    query_name : str
        Key in ``TEMPLATES``. Names ending in ``_join`` need two or more
        tables.
    database : str
        Database (schema) name. Validated as an identifier.
    time_column : str
        Timestamp column used for the window filter.
    join_column : str
        Column used in ``USING (...)`` for joins. Falls back to
        ``time_column`` when empty.
    start : datetime
        Inclusive window start.
    end : datetime
        Exclusive window end. Must be after ``start``.
    table_name : list of str, optional
        Tables to query. The first is the ``FROM`` target; the rest are
        joined to it.
    extra_filters : list of str, optional
        Raw SQL predicate fragments (e.g. ``"region = 'us'"``) that are
        AND-ed onto the ``WHERE`` clause.

    Returns
    -------
    str
        The rendered SQL statement.

    Raises
    ------
    ValueError
        If the query name is unknown, an identifier is invalid, a join query
        has fewer than two tables, or ``end`` is not after ``start``.

    Warnings
    --------
    ``extra_filters`` are inserted as-is. Only source them from trusted
    configuration, never from raw user input.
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
