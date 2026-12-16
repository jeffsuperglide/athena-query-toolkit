"""
Typer CLI for athena-query-toolkit.

Entry point installed as `aqt` (see pyproject.toml [project.scripts]).

Design notes:
  - Individual flags exist for common settings (--auth-backend, --region,
    --database, --dsn, --env-file, etc).
  - When there are too many flags to manage, pass --options pointing at a
    TOML file (see config.example.toml) instead. Any flag you also pass on
    the command line overrides the value from the TOML file.
  - Credentials (username/password/DSN creds) always come from the .env
    file (or process environment), never from CLI flags, to avoid leaking
    secrets into shell history / process lists.
"""

from __future__ import annotations

import typer

from .config import AppConfig
from .core.runner import run_time_window_query
from .querys.templates import available_query_names
from .utils.logging import configure_logging, get_logger
from .utils.options import (
    AuthBackendOption,
    AwsProfileOption,
    DatabaseOption,
    DnsOption,
    DriverOption,
    EndDateOption,
    EnvFileOption,
    LastDaysOption,
    OptionsFile,
    OutputCsvOption,
    QueryNameOption,
    RegionOption,
    S3OutputLocationOption,
    StartDateOption,
    TimeColumnOption,
    WindowGrainOption,
    WorkgroupOption,
)
from .utils.time_windows import last_n_days

logger = get_logger(__name__)

# Define the app and subcommands.
app = typer.Typer(
    name="aqt",
    help="Query AWS Athena (boto3) or an ODBC DSN (pyodbc) for time-windowed data.",
    add_completion=True,
)
query_app = typer.Typer(help="Run and inspect time-windowed queries.")
app.add_typer(query_app, name="query")


def _build_overrides(
    auth_backend,
    region,
    workgroup,
    database,
    s3_output_location,
    aws_profile,
    dsn,
    driver,
    time_column,
    window_grain,
):
    mapping = {
        "auth_backend": auth_backend,
        "athena.region": region,
        "athena.workgroup": workgroup,
        "athena.database": database,
        "athena.s3_output_location": s3_output_location,
        "athena.aws_profile": aws_profile,
        "odbc.dsn": dsn,
        "odbc.driver": driver,
        "query.time_column": time_column,
        "query.window_grain": window_grain,
    }
    return {k: v for k, v in mapping.items() if v is not None}


@query_app.command("run")
def query_run(
    start: StartDateOption = None,
    end: EndDateOption = None,
    last_days: LastDaysOption = None,
    query_name: QueryNameOption = None,
    options: OptionsFile = None,
    env_file: EnvFileOption = None,
    auth_backend: AuthBackendOption = None,
    region: RegionOption = None,
    workgroup: WorkgroupOption = None,
    database: DatabaseOption = None,
    s3_output_location: S3OutputLocationOption = None,
    aws_profile: AwsProfileOption = None,
    dsn: DnsOption = None,
    driver: DriverOption = None,
    time_column: TimeColumnOption = None,
    window_grain: WindowGrainOption = None,
    output_csv: OutputCsvOption = None,
):
    """Run a named time-windowed query and print or save the results."""
    overrides = _build_overrides(
        auth_backend,
        region,
        workgroup,
        database,
        s3_output_location,
        aws_profile,
        dsn,
        driver,
        time_column,
        window_grain,
    )

    cfg = AppConfig.load(
        options_path=str(options) if options else None,
        env_file=str(env_file) if env_file else None,
        overrides=overrides,
    )
    configure_logging(cfg.log_level)

    if last_days is not None:
        start, end = last_n_days(last_days)
    if not start or not end:
        logger.info("Provide either --start/--end or --last-days.")
        raise typer.Exit(code=1)

    df = run_time_window_query(cfg, start=start, end=end, query_name=query_name)

    if output_csv:
        df.to_csv(output_csv, index=False)
        logger.info(f"Wrote {len(df)} rows to {output_csv}")
    else:
        logger.info(df.to_string(index=False) if not df.empty else "No rows returned.")


@query_app.command("list-templates")
def list_templates():
    """List the available named SQL query templates."""
    for name in available_query_names():
        logger.info(f"- {name}")


@app.command("show-config")
def show_config(
    options: OptionsFile = None,
    env_file: EnvFileOption = None,
    auth_backend: AuthBackendOption = None,
):
    """Resolve and print the effective configuration (secrets redacted)."""
    cfg = AppConfig.load(
        options_path=str(options) if options else None,
        env_file=str(env_file) if env_file else None,
        overrides={"auth_backend": auth_backend} if auth_backend else None,
    )
    data = cfg.to_dict()
    data["credentials"] = {
        k: ("***" if v else None) for k, v in data["credentials"].items()
    }
    logger.info(data)


if __name__ == "__main__":
    app()
