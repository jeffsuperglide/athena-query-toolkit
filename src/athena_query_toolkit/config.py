"""
Configuration model + loader.

Resolves settings from (lowest to highest precedence):
  1. built-in defaults
  2. --options TOML file (general settings)
  3. .env file / process environment (credentials, and region, AWS profile
     and ODBC DNS/driver when set)
  4. explicit CLI overrides (passed in as kwargs by cli.py)
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any

import typer
from dotenv import load_dotenv

from athena_query_toolkit.core.dss import is_irregular_pathname, validate_dss_pathname

DEFAULT_ENV_FILE = ".env"

DEFAULT_REGION = "us-east-1"

REGION_ENV_VARS = (
    "AWS_DEFAULT_REGION",
    "AWS_REGION",
    "AQT_DEFAULT_REGION",
    "AQT_REGION",
)

AWS_PROFILE_ENV_VARS = (
    "AWS_PROFILE",
    "AQT_PROFILE",
)

ACCESS_KEY_ID_ENV_VARS = (
    "AWS_ACCESS_KEY_ID",
    "AQT_ACCESS_KEY_ID",
)

SECRET_ACCESS_KEY_ID_ENV_VARS = (
    "AWS_SECRET_ACCESS_KEY",
    "AQT_SECRET_ACCESS_KEY",
)

SESSION_TOKEN_ENV_VARS = (
    "AWS_SESSION_TOKEN",
    "AQT_SESSION_TOKEN",
)

ODBC_DNS_ENV_VARS = ("AQT_ODBC_DNS",)
ODBC_DRIVER_ENV_VARS = ("AQT_ODBC_DRIVER",)
ODBC_USERNAME_ENV_VARS = ("AQT_ODBC_USERNAME",)
ODBC_PASSWORD_ENV_VARS = ("AQT_ODBC_PASSWORD",)


def _first_env(names: tuple[str, ...]) -> str | None:
    """
    Return the first non-empty environment variable among `names`.

    Parameters
    ----------
    names : tuple of str
        Environment variable names, in priority order.

    Returns
    -------
    str or None
        The first non-empty value, or None if none is set.
    """

    for name in names:
        if value := os.getenv(name):
            return value


@dataclass(frozen=True)
class AwsCredentials:
    """
    AWS credential triple.

    Attributes
    ----------
    access_key_id, secret_access_key, session_token : str or None
        AWS credentials. The ``repr`` masks all three.
    """

    access_key_id: str | None = None
    secret_access_key: str | None = None
    session_token: str | None = None

    def __repr__(self) -> str:  # keep secrets out of logs
        return "AwsCredentials(access_key_id=***, secret_access_key=***, session_token=***)"


@dataclass(frozen=True)
class OdbcCredentials:
    """
    ODBC username and password, read from the environment.

    Attributes
    ----------
    odbc_username, odbc_password : str or None
        ODBC credentials. The ``repr`` masks both.
    """

    odbc_username: str | None = None
    odbc_password: str | None = None

    def __repr__(self) -> str:  # keep secrets out of logs
        return "OdbcCredentials(odbc_password=***, odbc_username=***)"


@dataclass
class AthenaSettings:
    """
    Settings for the boto3 / Athena backend.

    Attributes
    ----------
    region : str
        AWS region. Defaults to ``us-east-1``.
    workgroup : str
        Athena workgroup. Defaults to ``primary``.
    database : str
        Athena database name.
    s3_output_location : str
        S3 path where Athena writes query results. Required for the
        ``athena`` backend.
    aws_profile : str
        Named AWS profile. When set it takes priority over explicit keys.
    access_key_id, secret_access_key, session_token : str or None
        Explicit credentials, loaded from the environment. Hidden from
        ``repr``.
    """

    region: str = DEFAULT_REGION
    workgroup: str = "primary"
    database: str = ""
    s3_output_location: str = ""
    aws_profile: str = ""
    access_key_id: str | None = field(default=None, repr=False)
    secret_access_key: str | None = field(default=None, repr=False)
    session_token: str | None = field(default=None, repr=False)


@dataclass
class OdbcSettings:
    """
    Settings for the ODBC backend.

    Attributes
    ----------
    dns : str
        ODBC Device Service Name.
    driver : str
        Optional ODBC driver name.
    """

    dns: str = ""
    driver: str = ""


@dataclass
class QuerySettings:
    """
    Settings describing the query to run.

    Attributes
    ----------
    query_name : str
        Name of the SQL template.
    table_name : list of str
        Tables to query. The first is the main table; the rest are joined.
    time_column : str
        Column used for the time-window filter.
    join_column : str
        Column used to join tables. Falls back to ``time_column``.
    extra_filters : list
        Raw SQL predicates added to the WHERE clause. Use trusted values
        only.
    """

    query_name: str = ""
    table_name: list[str] = field(default_factory=list)
    time_column: str = ""
    join_column: str = ""
    extra_filters: list = field(default_factory=list)


@dataclass
class DssRecord:
    """
    One HEC-DSS time series to write.

    Attributes
    ----------
    pathname : str
        HEC-DSS pathname ``/A/B/C/D/E/F/``.
    units : str
        Units of the values.
    dtype : str
        HEC-DSS data type.
    value_column : str
        DataFrame column holding the values.
    irregular_ts : bool
        True for an irregular series. Set during validation from the E part
        of the pathname.
    is_valid : bool
        True once the pathname passes validation.
    """

    pathname: str = ""
    units: str = ""
    dtype: str = ""
    value_column: str = ""
    irregular_ts: bool = False
    is_valid: bool = False

    def get(self, name: str, default: Any = None) -> Any:
        """
        Get a field by name, like ``dict.get``.

        Parameters
        ----------
        name : str
            Field name.
        default : Any, optional
            Value returned when ``name`` is not a field.

        Returns
        -------
        Any
            The field value, or ``default``.
        """
        if name in {f.name for f in fields(self)}:
            return getattr(self, name)
        return default

    # Optional: dict-style access, e.g. rec["units"]
    def __getitem__(self, name: str) -> Any:
        """
        Get a field by name using ``record["name"]`` syntax.

        Raises
        ------
        KeyError
            If ``name`` is not a field.
        """
        if name in {f.name for f in fields(self)}:
            return getattr(self, name)
        raise KeyError(name)

    def to_dict(self) -> dict:
        """Return the record as a plain dict."""
        return asdict(self)


@dataclass
class DssSettings:
    """
    HEC-DSS output settings.

    Attributes
    ----------
    dssfile : str
        Output DSS file. Defaults to ``./athena_data.dss``.
    dssrecords : list of DssRecord
        Time series to write.
    """

    dssfile: str = "./athena_data.dss"
    dssrecords: list[DssRecord] = field(default_factory=list)


@dataclass
class AppConfig:
    """
    Complete application configuration.

    Build it with `AppConfig.load` rather than directly.

    Attributes
    ----------
    auth_backend : str
        ``"athena"`` (boto3) or ``"odbc"`` (pyodbc).
    env_file : str
        Path to the ``.env`` file with credentials.
    log_level : str
        Logging level name.
    athena : AthenaSettings
        Athena backend settings.
    odbc : OdbcSettings
        ODBC backend settings.
    query : QuerySettings
        Query settings.
    odbc_credentials : OdbcCredentials
        ODBC username and password.
    dss_settings : DssSettings
        HEC-DSS output settings.
    """

    auth_backend: str = "athena"  # "athena" or "odbc"
    env_file: str = DEFAULT_ENV_FILE
    log_level: str = "INFO"

    athena: AthenaSettings = field(default_factory=AthenaSettings)
    odbc: OdbcSettings = field(default_factory=OdbcSettings)
    query: QuerySettings = field(default_factory=QuerySettings)
    odbc_credentials: OdbcCredentials = field(default_factory=OdbcCredentials)
    dss_settings: DssSettings = field(default_factory=DssSettings)

    @classmethod
    def load(
        cls,
        options_path: str | None = None,
        env_file: str | None = None,
        overrides: dict | None = None,
    ) -> AppConfig:
        """
        Build an AppConfig by layering: defaults -> TOML options -> env file
        (secrets) -> explicit overrides dict.

        `overrides` is a flat dict of CLI-provided values; keys map to
        dotted paths like "athena.region" or top-level like "auth_backend".
        Only non-None values should be included by the caller (cli.py).

        Parameters
        ----------
        options_path : str, optional
            Path to the TOML options file.
        env_file : str, optional
            Path to the ``.env`` file. Defaults to ``general.env_file`` from
            the TOML file, then ``.env``.
        overrides : dict, optional
            Highest-priority values. ``None`` values are ignored.

        Returns
        -------
        AppConfig
            The resolved and validated configuration.

        Raises
        ------
        FileNotFoundError
            If ``options_path`` does not exist.
        ValueError
            If validation fails.
        """
        cfg = cls()

        if options_path:
            cfg._apply_toml(Path(options_path))

        resolved_env_file = env_file or cfg.env_file or DEFAULT_ENV_FILE
        cfg.env_file = resolved_env_file
        cfg._load_credentials_from_env(resolved_env_file)

        if overrides:
            cfg._apply_overrides(overrides)

        cfg.validate()
        return cfg

    def _apply_toml(self, path: Path) -> None:
        """
        Apply settings from a TOML options file.

        Reads the ``general``, ``athena``, ``odbc``, ``query`` and ``dss``
        tables. Missing keys keep their current values.

        Parameters
        ----------
        path : pathlib.Path
            TOML file to read.

        Raises
        ------
        FileNotFoundError
            If ``path`` does not exist.
        """
        if not path.exists():
            raise FileNotFoundError(f"--options TOML file not found: {path}")
        with path.open("rb") as fh:
            data = tomllib.load(fh)

        # general table in config
        general = data.get("general", {})
        self.auth_backend = general.get("auth_backend", self.auth_backend)
        self.env_file = general.get("env_file", self.env_file)
        self.log_level = general.get("log_level", self.log_level)

        # athena table in config
        athena = data.get("athena", {})
        self.athena = AthenaSettings(
            region=athena.get("region", self.athena.region),
            workgroup=athena.get("workgroup", self.athena.workgroup),
            database=athena.get("database", self.athena.database),
            s3_output_location=athena.get(
                "s3_output_location", self.athena.s3_output_location
            ),
            aws_profile=athena.get("aws_profile", self.athena.aws_profile),
        )

        # obdc table in config
        odbc = data.get("odbc", {})
        self.odbc = OdbcSettings(
            dns=odbc.get("dns", self.odbc.dns),
            driver=odbc.get("driver", self.odbc.driver),
        )

        # query table in config
        query = data.get("query", {})
        self.query = QuerySettings(
            query_name=query.get("query_name", self.query.query_name),
            table_name=query.get("table_name", self.query.table_name),
            time_column=query.get("time_column", self.query.time_column),
            join_column=query.get("join_column", self.query.join_column),
            extra_filters=query.get("extra_filters", self.query.extra_filters),
        )

        # DSS table configs
        dss_settings = data.get("dss", {})
        self.dss_settings = DssSettings(
            dssfile=dss_settings.get("dssfile", self.dss_settings.dssfile),
            dssrecords=[DssRecord(**r) for r in dss_settings.get("records", [])],
        )

    def _load_credentials_from_env(self, env_file: str) -> None:
        """
        Load credentials and environment-based settings.

        Loads ``env_file`` if it exists (overriding existing variables);
        otherwise uses the process environment. Region, AWS profile, AWS
        keys and ODBC DNS/driver replace TOML values when set. ODBC
        username and password are read here only.

        Parameters
        ----------
        env_file : str
            Path to the ``.env`` file. ``~`` is expanded.
        """
        env_path = Path(env_file).expanduser()
        if env_path.exists():
            load_dotenv(dotenv_path=env_path, override=True)
        # else: silently fall back to whatever is already in os.environ

        # AWS / Athena: env wins over TOML; CLI overrides still win over env.
        self.athena.region = _first_env(REGION_ENV_VARS) or self.athena.region
        self.athena.aws_profile = (
            _first_env(AWS_PROFILE_ENV_VARS) or self.athena.aws_profile
        )
        self.athena.access_key_id = (
            _first_env(ACCESS_KEY_ID_ENV_VARS) or self.athena.access_key_id
        )
        self.athena.secret_access_key = (
            _first_env(SECRET_ACCESS_KEY_ID_ENV_VARS) or self.athena.secret_access_key
        )
        self.athena.session_token = (
            _first_env(SESSION_TOKEN_ENV_VARS) or self.athena.session_token
        )

        # ODBC: env wins over TOML
        self.odbc.dns = _first_env(ODBC_DNS_ENV_VARS) or self.odbc.dns
        self.odbc.driver = _first_env(ODBC_DRIVER_ENV_VARS) or self.odbc.driver
        self.odbc_credentials = OdbcCredentials(
            odbc_username=_first_env(ODBC_USERNAME_ENV_VARS),
            odbc_password=_first_env(ODBC_PASSWORD_ENV_VARS),
        )

    def _apply_overrides(self, overrides: dict) -> None:
        """
        Apply flat or dotted overrides to the config in place.

        Parameters
        ----------
        overrides : dict
            Keys are attribute names (``"auth_backend"``) or dotted paths
            (``"athena.region"``). ``None`` values are skipped.
        """
        for dotted_key, value in overrides.items():
            if value is None:
                continue
            parts = dotted_key.split(".")
            target = self
            for part in parts[:-1]:
                target = getattr(target, part)
            setattr(target, parts[-1], value)

    def validate(self) -> None:
        """
        Check the configuration and normalize DSS records.

        Verifies the backend and its required settings. For each DSS
        record with a pathname, validates it, then stores the pathname,
        ``is_valid`` and ``irregular_ts``. Invalid pathnames print a red
        message instead of raising.

        Raises
        ------
        ValueError
            If ``auth_backend`` is unknown, AWS credentials are
            incomplete, ``athena.s3_output_location`` is missing, or the
            ODBC DNS, username or password is missing.
        """
        if self.auth_backend not in ("athena", "odbc"):
            raise ValueError(
                f"auth_backend must be 'athena' or 'odbc', got {self.auth_backend!r}"
            )
        if self.auth_backend == "athena":
            a = self.athena
            if bool(a.access_key_id) != bool(a.secret_access_key):
                raise ValueError(
                    "Incomplete AWS credentials: set both the access key ID and "
                    "secret access key (AQT_AWS_* or AWS_*)."
                )
            if not a.s3_output_location:
                raise ValueError(
                    "athena.s3_output_location must be set (query result bucket)."
                )
        else:
            if not self.odbc.dns:
                raise ValueError("odbc.dns (Data Source Name) must be set.")
            c = self.odbc_credentials
            if not c.odbc_username or not c.odbc_password:
                raise ValueError(
                    "ODBC auth requires AQT_ODBC_USERNAME/AQT_ODBC_PASSWORD."
                )

        # validate the dss records
        for r, record in enumerate(self.dss_settings.dssrecords):
            if pathname := record.get("pathname"):
                is_valid, result = validate_dss_pathname(pathname, fix=False)

                if is_valid:
                    irregular = is_irregular_pathname(result)
                    self.dss_settings.dssrecords[r].pathname = result
                    self.dss_settings.dssrecords[r].is_valid = is_valid
                    self.dss_settings.dssrecords[r].irregular_ts = irregular
                else:
                    typer.secho(f"{result}\n{record.to_dict()}", fg=typer.colors.RED, bold=True)

    def to_dict(self) -> dict:
        """
        Return the configuration as a dict with secrets masked.

        Returns
        -------
        dict
            Nested dict. AWS keys, session token and ODBC password are
            replaced with ``"***"`` when set.
        """
        data = asdict(self)
        for key in ("access_key_id", "secret_access_key", "session_token"):
            if data["athena"].get(key):
                data["athena"][key] = "***"
        if data["odbc_credentials"].get("odbc_password"):
            data["odbc_credentials"]["odbc_password"] = "***"

        return data
