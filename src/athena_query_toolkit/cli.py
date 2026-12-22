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
from pathlib import Path

import typer

from .config import AppConfig

# from .core.dss import is_irregular_pathname, validate_dss_pathname
from .core.dss import to_dss

# from .core.runner import run_time_window_query
from .querys.templates import available_query_names

# from .utils.logging import configure_logging, get_logger
from .utils.logging import get_logger
from .utils.options import (
    AuthBackendOption,
    AwsProfileOption,
    DatabaseOption,
    DataTypeOption,
    DnsOption,
    DriverOption,
    DssFileOption,
    EndDateOption,
    EnvFileOption,
    LastDaysOption,
    OptionsFile,
    OutputCsvOption,
    PathnameOption,
    QueryNameOption,
    RegionOption,
    S3OutputLocationOption,
    StartDateOption,
    TableNameOption,
    TimeColumnOption,
    UnitsOption,
    ValueColumnOption,
    WindowGrainOption,
    WorkgroupOption,
)
from .utils.shared import fetch_df

# from .utils.time_windows import last_n_days

logger = get_logger(__name__)

# Define the app and subcommands.
app = typer.Typer(
    name="aqt",
    help="Query AWS Athena (boto3) or an ODBC DNS (pyodbc) for time-windowed data.",
    add_completion=True,
)
query_app = typer.Typer(help="Run and inspect time-windowed queries.")
app.add_typer(query_app, name="query")


# def _build_overrides(
#     auth_backend,
#     region,
#     workgroup,
#     database,
#     s3_output_location,
#     aws_profile,
#     dns,
#     driver,
#     time_column,
#     window_grain,
#     table_name,
# ):
#     mapping = {
#         "auth_backend": auth_backend,
#         "athena.region": region,
#         "athena.workgroup": workgroup,
#         "athena.database": database,
#         "athena.s3_output_location": s3_output_location,
#         "athena.aws_profile": aws_profile,
#         "odbc.dns": dns,
#         "odbc.driver": driver,
#         "query.time_column": time_column,
#         "query.window_grain": window_grain,
#         "query.table_name": table_name,
#     }
#     return {k: v for k, v in mapping.items() if v is not None}


@query_app.command("run")
def query_run(
    options: OptionsFile,  # required
    start: StartDateOption = None,
    end: EndDateOption = None,
    last_days: LastDaysOption = None,
    database: DatabaseOption = None,
    table_name: TableNameOption = None,
    time_column: TimeColumnOption = None,
    query_name: QueryNameOption = None,
    env_file: EnvFileOption = None,
    auth_backend: AuthBackendOption = None,
    region: RegionOption = None,
    workgroup: WorkgroupOption = None,
    s3_output_location: S3OutputLocationOption = None,
    aws_profile: AwsProfileOption = None,
    dns: DnsOption = None,
    driver: DriverOption = None,
    window_grain: WindowGrainOption = None,
    output_csv: OutputCsvOption = None,
):
    """Run a named time-windowed query and print or save the results."""
    # overrides = _build_overrides(
    #     auth_backend,
    #     region,
    #     workgroup,
    #     database,
    #     s3_output_location,
    #     aws_profile,
    #     dns,
    #     driver,
    #     time_column,
    #     window_grain,
    #     table_name,
    # )

    # cfg = AppConfig.load(
    #     options_path=str(options) if options else None,
    #     env_file=str(env_file) if env_file else None,
    #     overrides=overrides,
    # )
    # configure_logging(cfg.log_level)

    # if last_days is not None:
    #     start, end = last_n_days(last_days)
    # if not start or not end:
    #     typer.echo("Provide either --start/--end or --last-days.", err=True)
    #     raise typer.Exit(code=1)

    # df = run_time_window_query(
    #     cfg, start=start, end=end, table_name=table_name, query_name=query_name
    # )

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
            "window_grain": window_grain,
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
    dss_file: DssFileOption = Path("./athena_data.dss"),
    start: StartDateOption = None,
    end: EndDateOption = None,
    last_days: LastDaysOption = None,
    database: DatabaseOption = None,
    table_name: TableNameOption = None,
    time_column: TimeColumnOption = None,
    query_name: QueryNameOption = None,
    env_file: EnvFileOption = None,
    auth_backend: AuthBackendOption = None,
    region: RegionOption = None,
    workgroup: WorkgroupOption = None,
    s3_output_location: S3OutputLocationOption = None,
    aws_profile: AwsProfileOption = None,
    dns: DnsOption = None,
    driver: DriverOption = None,
    window_grain: WindowGrainOption = None,
    pathname: PathnameOption = None,  # required and checked in config load
    units: UnitsOption = None,
    dtype: DataTypeOption = None,
    value_column: ValueColumnOption = None,
):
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
            "window_grain": window_grain,
            "pathname": pathname,
            "units": units,
            "dtype": dtype,
            "value_column": value_column,
        },
    )

    logger.debug(f"Application configurations: {vars(cfg)}")

    to_dss(
        dss_file,
        df,
        time_column=cfg.query.time_column,
        value_column=cfg.dss_settings.value_column,
        irregular=cfg.dss_settings.irregular_ts,
        dss_pathname=cfg.dss_settings.pathname,
        dss_units=cfg.dss_settings.units,
        dss_dtype=cfg.dss_settings.dtype,
    )


@query_app.command("list-templates")
def list_templates():
    """List the available named SQL query templates."""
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
    """
    cfg = AppConfig.load(
        options_path=str(options) if options else None,
        env_file=str(env_file) if env_file else None,
        overrides={"auth_backend": auth_backend} if auth_backend else None,
    )

    typer.echo(json.dumps(cfg.to_dict(), indent=2, default=str))


def main():
    app()
