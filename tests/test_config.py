import textwrap
from pathlib import Path

import pytest

from athena_query_toolkit.config import AppConfig


def _write(path, content):
    path.write_text(textwrap.dedent(content))


def test_load_from_toml_and_env(tmp_path):
    env_path = Path(tmp_path / ".env")
    _write(
        env_path,
        """
        AQT_ODBC_USERNAME=alice
        AQT_ODBC_PASSWORD=secret

        AWS_ACCESS_KEY_ID=EXAMPLE_ACCESS_KEY_ID
        AWS_SECRET_ACCESS_KEY=EXAMPLE_SECRET_ACCESS_KEY
        """,
    )

    toml_path = tmp_path / "config.toml"
    _write(
        toml_path,
        f"""
        [general]
            auth_backend = "athena"
            env_file = "{env_path.as_posix()}"
            log_level = "INFO"

        [athena]
            region = "us-east-1"
            workgroup = "primary"
            database = "analytics"
            s3_output_location = "s3://my-athena-query-results/output/"
        """,
    )

    cfg = AppConfig.load(options_path=str(toml_path))
    assert cfg.auth_backend == "athena"
    assert cfg.athena.region == "us-east-1"
    assert cfg.odbc_credentials.odbc_username == "alice"
    assert cfg.odbc_credentials.odbc_password == "secret"
    assert cfg.athena.access_key_id == "EXAMPLE_ACCESS_KEY_ID"
    assert cfg.athena.secret_access_key == "EXAMPLE_SECRET_ACCESS_KEY"


def test_cli_override_wins_over_toml(tmp_path):
    env_path = Path(tmp_path / ".env")
    _write(
        env_path,
        """
        AQT_ODBC_USERNAME=alice
        AQT_ODBC_PASSWORD=secret
        """,
    )

    toml_path = Path(tmp_path / "config.toml")
    _write(
        toml_path,
        f"""
        [general]
            env_file = "{env_path.as_posix()}"

        [athena]
            region = "us-west-2"
            database = "analytics"
            s3_output_location = "s3://bucket/output/"
        """,
    )

    cfg = AppConfig.load(
        options_path=str(toml_path),
        overrides={"athena.region": "us-east-1"},
    )

    assert cfg.athena.region == "us-east-1"


def test_missing_credentials_raises(tmp_path):
    toml_path = Path(tmp_path / "config.toml")
    _write(
        toml_path,
        """
        [general]
            env_file = "{}"

        [athena]
            s3_output_location = "s3://bucket/output/"
        """.format(str(tmp_path / "nonexistent.env")),
    )

    with pytest.raises(ValueError):
        AppConfig.load(options_path=str(toml_path))
