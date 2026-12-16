import textwrap

import pytest

from athena_query_toolkit.config import AppConfig


def _write(path, content):
    path.write_text(textwrap.dedent(content))


def test_load_from_toml_and_env(tmp_path):
    env_path = tmp_path / ".env"
    _write(
        env_path,
        """
        AQT_USERNAME=alice
        AQT_PASSWORD=secret
    """,
    )

    toml_path = tmp_path / "config.toml"
    _write(
        toml_path,
        """
        [general]
        auth_backend = "athena"
        env_file = "%s"

        [athena]
        region = "us-west-2"
        database = "analytics"
        s3_output_location = "s3://bucket/output/"
    """ % str(env_path),
    )

    cfg = AppConfig.load(options_path=str(toml_path))
    assert cfg.auth_backend == "athena"
    assert cfg.athena.region == "us-west-2"
    assert cfg.credentials.username == "alice"
    assert cfg.credentials.password == "secret"


def test_cli_override_wins_over_toml(tmp_path):
    env_path = tmp_path / ".env"
    _write(env_path, "AQT_USERNAME=alice\nAQT_PASSWORD=secret\n")

    toml_path = tmp_path / "config.toml"
    _write(
        toml_path,
        """
        [general]
        env_file = "%s"

        [athena]
        region = "us-west-2"
        database = "analytics"
        s3_output_location = "s3://bucket/output/"
    """ % str(env_path),
    )

    cfg = AppConfig.load(
        options_path=str(toml_path),
        overrides={"athena.region": "eu-west-1"},
    )
    assert cfg.athena.region == "eu-west-1"


def test_missing_credentials_raises(tmp_path):
    toml_path = tmp_path / "config.toml"
    _write(
        toml_path,
        """
        [general]
        env_file = "%s"

        [athena]
        s3_output_location = "s3://bucket/output/"
    """ % str(tmp_path / "nonexistent.env"),
    )

    with pytest.raises(ValueError):
        AppConfig.load(options_path=str(toml_path))
