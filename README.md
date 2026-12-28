# athena-query-toolkit

Command line tools for accessing Lakehouse data (AWS Athena or an ODBC DNS) with
an option to save results to HEC-DSS files.

The package is both:

1. An **importable library** (`import athena_query_toolkit`) for building your own
   scripts that pull time-windowed data.
2. A **CLI** (`aqt ...`), built with Typer, that wraps the same core logic.

Requires Python 3.13 or newer.

## Authentication backends

- **boto3 + Athena** (`auth_backend = "athena"`, the default): AWS access keys,
  session token, or a named AWS profile, loaded from a `.env` file or the environment.
- **pyodbc + Device Service Name (DNS)** (`auth_backend = "odbc"`): connects through an
  ODBC driver using a configured DNS plus username/password.

Credentials are never passed on the command line. They live in a `.env` file
(default `./.env`, or a path set with `--env-file` / `general.env_file`) or in the
process environment.

## Quickstart

    pip install athena-query-toolkit

    # edit .env with your credentials
    cp .env.example .env

    # edit config.toml with your workgroup/database/dns/etc.
    cp config.example.toml config.toml

    # check configurations
    aqt show-config --options config.toml

    # run a query to display data
    aqt query run --options config.toml --start 2026-09-01 --end 2026-09-15

## CLI commands

`--options` (path to a TOML file) is required for every command. Any flag you also
pass overrides the value from the TOML file.

| Command                    | Purpose                                                                                       |
| -------------------------- | --------------------------------------------------------------------------------------------- |
| `aqt query run`            | Run a named time-windowed query and print the result, or write it to CSV with `--output-csv`. |
| `aqt query to-dss`         | Run the query and write the result to a HEC-DSS file.                                         |
| `aqt query list-templates` | List the available named SQL query templates.                                                 |
| `aqt show-config`          | Print the resolved configuration as JSON, with secrets redacted.                              |

Run `aqt --help` or `aqt <command> --help` for the full flag list.

### Time window

Use either `--start` / `--end` (ISO format, e.g. `2026-09-01` or `2026-09-01 06:00`)
or `--last-days N`.

## Saving to HEC-DSS

`aqt query to-dss` writes one time series per `[[dss.records]]` defined in the configuration TOML file using the [`hecdss`](https://pypi.org/project/hecdss/) package.

    aqt query to-dss --options config.toml --last-days 7

The `[dss]` table in your TOML file:

    [dss]
        dssfile = "path/to/athena_data.dss"

    [[dss.records]]
        pathname = "/BASIN/LOCATION/FLOW//1Hour/OBS/"
        units = "cfs"
        dtype = "PER-AVER"
        value_column = "value_column_name"

DSS-specific flags:

- `--dssfile`: output file.
- `--pathname`: HEC-DSS pathname in `/A/B/C/D/E/F/` form. A missing leading or trailing slash is added automatically; anything other than six parts is rejected.
- `--units`: parameter units.
- `--dtype`: HEC-DSS data type.
- `--value-column`: the table column to write as the series values.

If the pathname's E part (interval) starts with `IR`, such as `IR-DAY`, the series is
written as irregular; otherwise it is written as regular.

## Configuration

Settings are resolved in this order (highest wins):

1. Explicit CLI flags (e.g. `--region`, `--dns`)
2. Environment variables / `.env` file, for region, AWS profile, AWS credentials,
   and ODBC DNS, driver, username and password
3. Values from the TOML file passed with `--options`
4. Built-in defaults (region `us-east-1`, workgroup `primary`, backend `athena`)

### Environment variables

| Backend                     | Variables                                                                                                                      |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Athena                      | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION` / `AWS_REGION`, optional `AWS_PROFILE`, `AWS_SESSION_TOKEN` |
| Athena (alternative prefix) | `AQT_ACCESS_KEY_ID`, `AQT_SECRET_ACCESS_KEY`, `AQT_DEFAULT_REGION` / `AQT_REGION`, `AQT_PROFILE`, `AQT_SESSION_TOKEN`          |
| ODBC                        | `AQT_ODBC_USERNAME`, `AQT_ODBC_PASSWORD`, `AQT_ODBC_DNS`, optional `AQT_ODBC_DRIVER`                                           |

The `AWS_*` name is checked before the `AQT_*` name. If you set an access key ID you
must also set the secret access key.

### TOML tables

See `config.example.toml` for `[general]`, `[athena]`, `[odbc]` and `[query]`, plus the
`[dss]` table above. `athena.s3_output_location` is required for the Athena backend, and
`odbc.dns` plus the ODBC username and password are required for the ODBC backend.

## Using it as a library

    from athena_query_toolkit.config import AppConfig
    from athena_query_toolkit.core.dss import to_dss

    cfg = AppConfig.load(options_path="config.toml")

    # df is a pandas DataFrame you obtained from your query
    to_dss(
        "athena_data.dss",
        df,
        time_column=cfg.query.time_column,
        value_column=cfg.dss_settings.value_column,
        irregular=cfg.dss_settings.irregular_ts,
        dss_pathname=cfg.dss_settings.pathname,
        dss_units=cfg.dss_settings.units,
        dss_dtype=cfg.dss_settings.dtype,
    )

## Development

    uv sync
    uv run pytest
    uv run ruff check .

Versions are derived from git tags via `uv-dynamic-versioning`.

## License

Released under the [MIT License](LICENSE).
