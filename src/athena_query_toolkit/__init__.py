"""
athena_query_toolkit
=====================

Importable core library + Typer CLI for pulling time-windowed data out of
AWS Athena (via boto3) or an ODBC Device Service Name (via pyodbc).

Typical library usage:

    from athena_query_toolkit.config import AppConfig
    from athena_query_toolkit.core.runner import run_time_window_query

    cfg = AppConfig.load(options_path="config.toml")
    df = run_time_window_query(cfg, start="2026-09-01", end="2026-09-15")
"""

from athena_query_toolkit.config import AppConfig
from athena_query_toolkit.core.runner import run_time_window_query

__all__ = ["AppConfig", "run_time_window_query"]
__version__ = "0.1.0"