"""
High-level entry points meant for both the CLI and direct library import.

    from athena_query_toolkit.config import AppConfig
    from athena_query_toolkit.core.runner import run_time_window_query

    cfg = AppConfig.load(options_path="config.toml")
    df = run_time_window_query(cfg, start="2026-09-01", end="2026-09-15")
"""

from __future__ import annotations

from datetime import datetime

import pandas as pd

from athena_query_toolkit.config import AppConfig
from athena_query_toolkit.connections.athena_client import (
    run_athena_query,
)
from athena_query_toolkit.connections.odbc_client import run_odbc_query
from athena_query_toolkit.querys.builder import build_time_window_sql
from athena_query_toolkit.utils.logging import get_logger

logger = get_logger(__name__)


def run_time_window_query(
    cfg: AppConfig,
    start: datetime,
    end: datetime,
    table_name: list[str] | None = None,
    query_name: str | None = None,
) -> pd.DataFrame:
    """
    Build and run a named time-windowed query.

    Parameters
    ----------
    cfg : AppConfig
        Resolved configuration. ``cfg.auth_backend`` selects the backend.
    start : datetime
        Inclusive window start.
    end : datetime
        Exclusive window end. Must be after ``start``.
    table_name : list of str, optional
        Tables to query. Defaults to ``cfg.query.table_name``.
    query_name : str, optional
        Name of the SQL template. Defaults to ``cfg.query.query_name``.

    Returns
    -------
    pandas.DataFrame
        Query results.

    Raises
    ------
    ValueError
        If ``cfg.auth_backend`` is not ``"athena"`` or ``"odbc"``, or if
        the SQL builder rejects the inputs.
    """
    resolved_query_name = query_name or cfg.query.query_name
    resolved_table_name = table_name or cfg.query.table_name

    sql = build_time_window_sql(
        query_name=resolved_query_name,
        database=(
            cfg.athena.database if cfg.auth_backend == "athena" else "dbo"
        ),  # TODO: check "dbo" works with odbc
        time_column=cfg.query.time_column,
        join_column=cfg.query.join_column,
        start=start,
        end=end,
        table_name=resolved_table_name,
        extra_filters=cfg.query.extra_filters,
    )
    logger.info("Running query %r for window (%s, %s)", resolved_query_name, start, end)
    logger.debug("SQL:\n%s", sql)

    if cfg.auth_backend == "athena":
        return run_athena_query(cfg, sql)
    elif cfg.auth_backend == "odbc":
        return run_odbc_query(cfg, sql)
    else:
        raise ValueError(f"Unsupported auth_backend: {cfg.auth_backend!r}")
