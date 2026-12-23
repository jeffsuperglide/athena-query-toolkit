"""
Query execution via pyodbc against a Device Service Name (DNS).
"""

from __future__ import annotations

import pandas as pd

from athena_query_toolkit.auth.odbc_auth import build_odbc_connection_string
from athena_query_toolkit.config import AppConfig
from athena_query_toolkit.utils.logging import get_logger

logger = get_logger(__name__)


def run_odbc_query(cfg: AppConfig, sql: str) -> pd.DataFrame:
    """
    Execute SQL against the configured ODBC DNS.

    Parameters
    ----------
    cfg : AppConfig
        Resolved configuration with ODBC settings and credentials.
    sql : str
        SQL statement to execute.

    Returns
    -------
    pandas.DataFrame
        Query results.

    Raises
    ------
    ImportError
        If ``pyodbc`` is not installed.
    ValueError
        If the ODBC settings or credentials are incomplete.
    """
    try:
        import pyodbc
    except ImportError as exc:
        raise ImportError(
            "pyodbc is required for ODBC auth. Install with: pip install "
            "'athena-query-toolkit[odbc]'"
        ) from exc

    conn_str = build_odbc_connection_string(cfg)
    logger.debug("Opening ODBC connection via DNS=%s", cfg.odbc.dns)

    with pyodbc.connect(conn_str) as conn:
        return pd.read_sql(sql, conn)
