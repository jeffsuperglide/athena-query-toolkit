"""
Defining type options
"""

from __future__ import annotations

from typing import Annotated, TypeAlias

import typer

from athena_query_toolkit.querys.templates import available_query_names

StartDateOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--start",
        help="Window start, ISO format, " "YYYY-MM-DDTHH:MM, 'YYYY-MM-DD HH:MM'.",
    ),
]

EndDateOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--end",
        help="Window end, ISO format, " "YYYY-MM-DDTHH:MM, 'YYYY-MM-DD HH:MM'.",
    ),
]

LastDaysOption: TypeAlias = Annotated[  # noqa: UP040
    int | None,
    typer.Option(
        "--last-days",
        help="Shortcut: use the last N days instead of --start/--end.",
    ),
]

QueryNameOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--query-name",
        help=f"Named query template. One of: {', '.join(available_query_names())}",
    ),
]

TableNameOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--table-name",
        help="Table name in the database.",
    ),
]

OptionsFile: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--options",
        help="Path to a TOML file of settings (see config.example.toml). "
        "CLI flags you also pass override values from this file.",
    ),
]

EnvFileOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--env-file",
        help="Path to a .env file with credentials. Defaults to .env in the "
        "current directory, or general.env_file from --options.",
    ),
]

AuthBackendOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--auth-backend",
        help="'athena' (boto3) or 'odbc' (pyodbc + DSN).",
    ),
]

RegionOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--region",
    ),
]

WorkgroupOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--workgroup",
    ),
]

DatabaseOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--database",
    ),
]

S3OutputLocationOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--s3-output-location",
    ),
]

AwsProfileOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--aws-profile",
    ),
]

DnsOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--dns",
        help="ODBC Device Service Name.",
    ),
]

DriverOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--driver",
    ),
]

TimeColumnOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--time-column",
    ),
]

WindowGrainOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--window-grain",
    ),
]

OutputCsvOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--output-csv",
        help="Write results to this CSV path instead of stdout.",
    ),
]
