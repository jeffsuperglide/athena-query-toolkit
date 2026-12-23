"""
Defining type options
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, TypeAlias

import typer
from hecdss.dss_type import DssType

from athena_query_toolkit.querys.templates import available_query_names

StartDateOption: TypeAlias = Annotated[  # noqa: UP040
    datetime | None,
    typer.Option(
        "--start",
        help="Window start, ISO format.",
        formats=["%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"],
    ),
]

EndDateOption: TypeAlias = Annotated[  # noqa: UP040
    datetime | None,
    typer.Option(
        "--end",
        help="Window end, ISO format.",
        formats=["%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"],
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
        help=f"Named query template. One of: {', '.join(available_query_names())}",  # type: ignore
    ),
]

OptionsFile: TypeAlias = Annotated[  # noqa: UP040
    str,
    typer.Option(
        "--options",
        help="Path to a TOML file of settings (see config.example.toml). "
        "CLI flags you also pass override values from this file.",
        rich_help_panel="Required Arguments",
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
        help="'athena' (boto3) or 'odbc' (pyodbc + DNS).  Defaults to 'athena'.",
    ),
]

RegionOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--region",
        help="AWS region.  Defaults to 'us-east-1'.",
    ),
]

WorkgroupOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--workgroup",
        help="AWS Workgroup. Defaults to 'primary'.",
        rich_help_panel="Override Arguments",
    ),
]

DatabaseOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--database",
        help="Database name.  Authentication backend defines database type.",
        rich_help_panel="Override Arguments",
    ),
]

TableNameOption: TypeAlias = Annotated[  # noqa: UP040
    list[str] | None,
    typer.Option(
        "--table-name",
        help="Table name in the database.",
    ),
]

TimeColumnOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--time-column",
        help="Column header name for the defined table name.",
        rich_help_panel="Override Arguments",
    ),
]

JoinColumnOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--join-column",
        help="Column header name for the defined table name.",
        rich_help_panel="Override Arguments",
    ),
]

S3OutputLocationOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--s3-output-location",
        help="Required S3 bucket path when using AWS Athena to store results "
        "and metadata of every query run.",
    ),
]

AwsProfileOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--aws-profile",
        help="A named collection of credentials and configuration settings "
        "stored locally on you machine.",
        rich_help_panel="Override Arguments",
    ),
]

DnsOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--dns",
        help="ODBC Device Service Name.",
        rich_help_panel="Override Arguments",
    ),
]

DriverOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--driver",
        help="ODBC Driver.",
        rich_help_panel="Override Arguments",
    ),
]

OutputCsvOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--output-csv",
        help="Write results to this CSV path instead of stdout.",
    ),
]

DssFileOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--dssfile",
        help="Path to a HEC-DSS file.",
    ),
]

ValueColumnOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--value-column",
        help="Table column header name to extract data from.",
        rich_help_panel="Override Arguments",
    ),
]

PathnameOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--pathname",
        help="HEC-DSS pathname (e.g., /A/B/C//E/F/).",
        rich_help_panel="Override Arguments",
    ),
]

UnitsOption: TypeAlias = Annotated[  # noqa: UP040
    str | None,
    typer.Option(
        "--units",
        help="Parameter units.",
        rich_help_panel="Override Arguments",
    ),
]

DataTypeOption: TypeAlias = Annotated[  # noqa: UP040
    DssType | None,
    typer.Option(
        "--dtype",
        help="Parameter data type",
        rich_help_panel="Override Arguments",
    ),
]
