"""
Typer CLI for athena-query-toolkit.

Entry point installed as `aqt` (see pyproject.toml [project.scripts]).

Design notes:
  - Individual flags exist for common settings (--auth-backend, --region,
    --database, --dns, --env-file, etc).
  - When there are too many flags to manage, pass --options pointing at a
    TOML file (see config.example.toml) instead. Any flag you also pass on
    the command line overrides the value from the TOML file.
  - Credentials (username/password/DNS creds) always come from the .env
    file (or process environment), never from CLI flags, to avoid leaking
    secrets into shell history / process lists.
"""

from __future__ import annotations

import json
from typing import Annotated

# from pathlib import Path
import typer

from .config import AppConfig
from .core.dss import to_dss
from .querys.templates import available_query_names, available_query_values
from .utils.logging import get_logger
from .utils.options import (
    AuthBackendOption,
    AwsProfileOption,
    DatabaseOption,
    # DataTypeOption,
    DnsOption,
    DriverOption,
    # DssFileOption,
    EndDateOption,
    EnvFileOption,
    JoinColumnOption,
    LastDaysOption,
    OptionsFile,
    OutputCsvOption,
    # PathnameOption,
    QueryNameOption,
    RegionOption,
    S3OutputLocationOption,
    StartDateOption,
    TableNameOption,
    TimeColumnOption,
    # UnitsOption,
    # ValueColumnOption,
    WorkgroupOption,
)
from .utils.shared import fetch_df

logger = get_logger(__name__)

# Define the app and subcommands.
app = typer.Typer(
    name="aqt",
    help="Query AWS Athena (boto3) or an ODBC DNS (pyodbc) for time-windowed data.",
    add_completion=True,
)
query_app = typer.Typer(help="Run and inspect time-windowed queries.")
app.add_typer(query_app, name="query")


@query_app.command("run")
def query_run(
    options: OptionsFile,  # required
    start: StartDateOption = None,
    end: EndDateOption = None,
    last_days: LastDaysOption = None,
    database: DatabaseOption = None,
    table_name: TableNameOption = None,
    time_column: TimeColumnOption = None,
    join_column: JoinColumnOption = None,
    query_name: QueryNameOption = None,
    env_file: EnvFileOption = None,
    auth_backend: AuthBackendOption = None,
    region: RegionOption = None,
    workgroup: WorkgroupOption = None,
    s3_output_location: S3OutputLocationOption = None,
    aws_profile: AwsProfileOption = None,
    dns: DnsOption = None,
    driver: DriverOption = None,
    output_csv: OutputCsvOption = None,
):
    """
    Run a named time-windowed query and print or save the results.

    Parameters
    ----------
    options : str
        Path to the TOML options file (required).
    start, end : datetime, optional
        Window bounds. Use these or ``last_days``.
    last_days : int, optional
        Use the last N days instead of ``start``/``end``.
    database, table_name, time_column, join_column, query_name : optional
        Query settings. Each overrides the TOML value when given.
    env_file : str, optional
        Path to the ``.env`` file with credentials.
    auth_backend, region, workgroup, s3_output_location, aws_profile : optional
        Athena and backend settings. Each overrides the TOML value.
    dns, driver : str, optional
        ODBC settings. Each overrides the TOML value.
    output_csv : str, optional
        If given, write results to this CSV path. Otherwise print a table
        to stdout.
    """
    df, _ = fetch_df(
        start,
        end,
        last_days,
        options,
        table_name,
        query_name,
        env_file,
        overrides={
            "region": region,
            "workgroup": workgroup,
            "database": database,
            "auth_backend": auth_backend,
            "aws_profile": aws_profile,
            "s3_output_location": s3_output_location,
            "dns": dns,
            "driver": driver,
            "time_column": time_column,
            "join_column": join_column,
        },
    )

    if output_csv:
        df.to_csv(output_csv, index=False)
        typer.echo(f"Wrote {len(df)} rows to {output_csv}")
    else:
        typer.echo(df.to_string(index=False) if not df.empty else "No rows returned.")


@query_app.command("to-dss")
def query_to_dss(
    options: OptionsFile,  # required
    start: StartDateOption = None,
    end: EndDateOption = None,
    last_days: LastDaysOption = None,
    database: DatabaseOption = None,
    table_name: TableNameOption = None,
    time_column: TimeColumnOption = None,
    join_column: JoinColumnOption = None,
    query_name: QueryNameOption = None,
    env_file: EnvFileOption = None,
    auth_backend: AuthBackendOption = None,
    region: RegionOption = None,
    workgroup: WorkgroupOption = None,
    s3_output_location: S3OutputLocationOption = None,
    aws_profile: AwsProfileOption = None,
    dns: DnsOption = None,
    driver: DriverOption = None,
    # dssfile: DssFileOption = None,
    # pathname: PathnameOption = None,  # required and checked in config load
    # units: UnitsOption = None,
    # dtype: DataTypeOption = None,
    # value_column: ValueColumnOption = None,
):
    """
    Run a time-windowed query and write the results to a HEC-DSS file.

    Takes the same query and connection options as ``query run``. The DSS
    file and one time series per record come from the ``[dss]`` table of
    the options file: each record maps a value column to a pathname,
    units and data type.

    Parameters
    ----------
    options : str
        Path to the TOML options file (required). Must define the DSS
        file and records.
    start, end : datetime, optional
        Window bounds. Use these or ``last_days``.
    last_days : int, optional
        Use the last N days instead of ``start``/``end``.
    database, table_name, time_column, join_column, query_name : optional
        Query settings. Each overrides the TOML value when given.
    env_file : str, optional
        Path to the ``.env`` file with credentials.
    auth_backend, region, workgroup, s3_output_location, aws_profile : optional
        Athena and backend settings. Each overrides the TOML value.
    dns, driver : str, optional
        ODBC settings. Each overrides the TOML value.
    """
    df, cfg = fetch_df(
        start,
        end,
        last_days,
        options,
        table_name,
        query_name,
        env_file,
        overrides={
            "region": region,
            "workgroup": workgroup,
            "auth_backend": auth_backend,
            "database": database,
            "s3_output_location": s3_output_location,
            "aws_profile": aws_profile,
            "dns": dns,
            "driver": driver,
            "time_column": time_column,
            "join_column": join_column,
            # "dssfile": dssfile,
            # "pathname": pathname,
            # "units": units,
            # "dtype": dtype,
            # "value_column": value_column,
        },
    )

    logger.debug(f"Application configurations: {vars(cfg)}")

    dssfile = cfg.dss_settings.dssfile

    for record in cfg.dss_settings.dssrecords:
        to_dss(
            dssfile,
            df,
            time_column=cfg.query.time_column,
            value_column=record.value_column,
            irregular=record.irregular_ts,
            dss_pathname=record.pathname,
            dss_units=record.units,
            dss_dtype=record.dtype,
        )


@query_app.command("list-templates")
def list_templates(
    with_query: Annotated[
        bool,
        typer.Option(
            "--with-query",
            is_flag=True,
        ),
    ] = False,
):
    """
    List the available named SQL query templates.

    Parameters
    ----------
    with_query : bool, default False
        If True, also print each template's SQL text.
    """
    if with_query:
        for k, v in available_query_values().items():
            typer.echo(f"{k}: {v}")
    else:
        for name in available_query_names():
            typer.echo(f"- {name}")


@app.command("show-config")
def show_config(
    options: OptionsFile,
    env_file: EnvFileOption = None,
    auth_backend: AuthBackendOption = None,
):
    """
    Resolve and print the effective configuration (secrets redacted).

    Parameters
    ----------
    options : str
        Path to the TOML options file.
    env_file : str, optional
        Path to the ``.env`` file with credentials.
    auth_backend : str, optional
        Overrides the backend from the options file.
    """
    cfg = AppConfig.load(
        options_path=str(options) if options else None,
        env_file=str(env_file) if env_file else None,
        overrides={"auth_backend": auth_backend} if auth_backend else None,
    )

    typer.echo(json.dumps(cfg.to_dict(), indent=2, default=str))


def main():
    """Run the ``aqt`` Typer application."""
    app()
