# athena-query-toolkit

A Python package that is both:

1. An **importable library** (`import athena_query_toolkit`) for building your own
   scripts that pull time-windowed data from AWS Athena.
2. A **CLI** (`aqt ...`), built with Typer, that wraps the same core logic.

## Two authentication paths

- **boto3 + Athena** — username/password style credentials (e.g. mapped to an
  AWS profile/SSO or Athena workgroup config) loaded from a `.env` file.
- **pyodbc + Device Service Name (DSN)** — connects through an ODBC driver
  using a configured DSN, plus username/password.

Credentials are never passed on the command line. They live in a `.env` file
(default location or a path you specify) or are read from the environment.

## Config precedence

For any given setting, the effective value is resolved in this order
(highest wins):

1. Explicit CLI flags (e.g. `--region`, `--dsn`)
2. Values from a TOML file passed via `--options config.toml`
3. Values from the `.env` file (secrets only: username/password)
4. Built-in defaults

This lets you keep a stable `config.toml` for "normal" settings and only pass
a `--options` flag instead of a dozen individual flags.

## Quickstart

    pip install -e ".[odbc,dev]"

    cp .env.example .env
    # edit .env with your credentials

    cp config.example.toml config.toml
    # edit config.toml with your workgroup/database/dsn/etc.

    aqt query run --options config.toml --start 2026-09-01 --end 2026-09-15

## Using it as a library

    from athena_query_toolkit.config import AppConfig
    from athena_query_toolkit.core.runner import run_time_window_query

    cfg = AppConfig.load(options_path="config.toml")
    df = run_time_window_query(cfg, start="2026-09-01", end="2026-09-15", query_name="daily_events")
    print(df.head())