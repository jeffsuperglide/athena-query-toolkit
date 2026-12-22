"""
Methods or options shared between cli commands and/or subcommands.
"""

import logging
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
    "window_grain": "query.window_grain",
    # dss
    "pathname": "dss.pathname",
    "units": "dss.units",
    "dtype": "dss.dtype",
    "value_column": "dss.value_column",
}


def build_overrides(**params):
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
    start: str | None,
    end: str | None,
    last_days: int | None,
    options: str,
    # database: str | None,
    table_name: str | None,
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
    cfg = AppConfig.load(
        options_path=str(options) if options else None,
        env_file=str(env_file) if env_file else None,
        overrides=overrides,
    )
    configure_logging(cfg.log_level)

    if last_days is not None:
        start, end = last_n_days(last_days)
    if not start or not end:
        typer.echo("Provide either --start/--end or --last-days.", err=True)
        raise typer.Exit(code=1)

    df = run_time_window_query(
        cfg, start=start, end=end, table_name=table_name, query_name=query_name
    )

    return df, cfg
