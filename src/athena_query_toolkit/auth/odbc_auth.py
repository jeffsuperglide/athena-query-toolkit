"""
pyodbc-based auth using a Device Service Name (DNS) + username/password.
"""

from __future__ import annotations

from athena_query_toolkit.config import AppConfig


def build_odbc_connection_string(cfg: AppConfig) -> str:
    """
    Build a DNS-based ODBC connection string.

    Parameters
    ----------
    cfg : AppConfig
        Resolved configuration. Uses ``cfg.odbc.dns``, ``cfg.odbc.driver``
        (optional) and ``cfg.odbc_credentials``.

    Returns
    -------
    str
        Semicolon-delimited connection string, e.g.
        ``"DNS=MY_DEVICE_DNS;UID=my_odbc_user;PWD=***;"``.

    Raises
    ------
    ValueError
        If the DNS, username or password is missing.

    Notes
    -----
    The returned string contains the plaintext password. Do not log it.
    """
    if not cfg.odbc.dns:
        raise ValueError("odbc.dns (Device Service Name) is required.")
    if not cfg.odbc_credentials.odbc_username or not cfg.odbc_credentials.odbc_password:
        raise ValueError("ODBC username/password are required (see .env).")

    parts = [f"DNS={cfg.odbc.dns}"]
    if cfg.odbc.driver:
        parts.append(f"DRIVER={cfg.odbc.driver}")
    parts.append(f"UID={cfg.odbc_credentials.odbc_username}")
    parts.append(f"PWD={cfg.odbc_credentials.odbc_password}")

    return ";".join(parts) + ";"
