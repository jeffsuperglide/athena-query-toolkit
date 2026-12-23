"""
Methods or options shared between cli commands and/or subcommands.
"""

import logging
from datetime import datetime
from typing import Any

import typer

from athena_query_toolkit.config import AppConfig
from athena_query_toolkit.core.runner import run_time_window_query
from athena_query_toolkit.utils.logging import configure_logging
from athena_query_toolkit.utils.time_windows import last_n_days

logger = logging.getLogger(__name__)

OVERRIDE_KEYS = {
    # general
    "auth_backend": "auth.backend",
    # connection
    "region": "athena.region",
    "workgroup": "athena.workgroup",
    "database": "athena.database",
    "s3_output_location": "athena.s3_output_location",
    "aws_profile": "athena.aws_profile",
    # odbc
    "dns": "odbc.dns",
    "driver": "odbc.driver",
    # query
    "table_name": "query.table_name",
    "time_column": "query.time_column",
    "join_column": "query.join_column",
    "window_grain": "query.window_grain",
    # dss
    "dssfile": "dss.dssfile",
}


def build_overrides(**params):
    """
    Map flat CLI parameter names to dotted config paths.

    Parameters
    ----------
    **params
        CLI values keyed by parameter name. Keys must appear in
        `OVERRIDE_KEYS`. ``None`` values are skipped.

    Returns
    -------
    dict or None
        Mapping of dotted config path to value, or None when nothing
        remains. Unmapped keys are skipped with a warning.
    """
    out: dict[str, Any] = {}
    for k, v in params.items():
        if v is None:
            continue

        dotted = OVERRIDE_KEYS.get(k, None)

        if dotted is None:
            logger.warning(f"No override key mapped for '{k}'")
            continue

        out[dotted] = v

    return out or None


def fetch_df(
    start: datetime | None,
    end: datetime | None,
    last_days: int | None,
    options: str,
    # database: str | None,
    table_name: list[str] | None,
    # time_column: str | None,
    query_name: str | None,
    env_file: str | None,
    # auth_backend: str | None,
    # region: str | None,
    # workgroup: str | None,
    # s3_output_location: str | None,
    # aws_profile: str | None,
    # dns: str | None,
    # driver: str | None,
    # window_grain: str | None,
    # output_csv: str | None,
    **overrides: dict,
):
    """
    Load configuration, resolve the time window and run the query.

    Parameters
    ----------
    start, end : datetime or None
        Explicit window bounds. Ignored for ``start`` when ``last_days`` is
        given; ``end`` is then used as the window end.
    last_days : int or None
        If set, use the last N days instead of an explicit start.
    options : str
        Path to the TOML options file.
    table_name : list of str or None
        Tables to query. Falls back to the config value.
    query_name : str or None
        SQL template name. Falls back to the config value.
    env_file : str or None
        Path to the ``.env`` file with credentials.
    **overrides
        Config overrides passed to `AppConfig.load`.

    Returns
    -------
    tuple of (pandas.DataFrame, AppConfig)
        Query results and the resolved configuration.

    Raises
    ------
    typer.Exit
        With code 1 if neither ``start``/``end`` nor ``last_days`` yields a
        window.
    """
    cfg = AppConfig.load(
        options_path=str(options) if options else None,
        env_file=str(env_file) if env_file else None,
        overrides=overrides,
    )
    configure_logging(cfg.log_level)

    if last_days is not None:
        start, end = last_n_days(last_days, end)
    if not start or not end:
        typer.echo("Provide either --start/--end or --last-days.", err=True)
        raise typer.Exit(code=1)

    df = run_time_window_query(
        cfg, start=start, end=end, table_name=table_name, query_name=query_name
    )

    return df, cfg
