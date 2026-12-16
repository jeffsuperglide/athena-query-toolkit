"""
pyodbc-based auth using a Device Service Name (DSN) + username/password.
"""

from __future__ import annotations

from athena_query_toolkit.config import AppConfig


def build_odbc_connection_string(cfg: AppConfig) -> str:
    """
    Build a DSN-based ODBC connection string.

    Example result:
        "DSN=MY_DEVICE_DSN;UID=my_odbc_user;PWD=***;"
    """
    if not cfg.odbc.dsn:
        raise ValueError("odbc.dsn (Device Service Name) is required.")
    if not cfg.credentials.odbc_username or not cfg.credentials.odbc_password:
        raise ValueError("ODBC username/password are required (see .env).")

    parts = [f"DSN={cfg.odbc.dsn}"]
    if cfg.odbc.driver:
        parts.append(f"DRIVER={cfg.odbc.driver}")
    parts.append(f"UID={cfg.credentials.odbc_username}")
    parts.append(f"PWD={cfg.credentials.odbc_password}")

    return ";".join(parts) + ";"
