"""
Resolve the first non-empty environment variables utilities.
"""

import os

from athena_query_toolkit.config import AppConfig

REGIONS = [
    "AQT_AWS_REGION",
    "AWS_DEFAULT_REGION",
    "AWS_REGION",
]

KEY_IDS = [
    "AQT_AWS_ACCESS_KEY_ID",
    "AWS_ACCESS_KEY_ID",
]

ACCESS_KEYS = [
    "AQT_AWS_SECRET_ACCESS_KEY",
    "AWS_SECRET_ACCESS_KEY",
]

SESSION_TOKENS = [
    "AQT_AWS_SESSION_TOKEN",
    "AWS_SESSION_TOKEN",
]


def _first_env(*names: str) -> str | None:
    """
    Return the first non-empty environment variable among `names`.
    """

    for name in names:
        if value := os.getenv(name):
            return value


def resolve_region(cfg: AppConfig) -> str | None:
    return _first_env(*REGIONS) or cfg.athena.region


def resolve_key_id() -> str | None:
    if key_id := _first_env(*KEY_IDS):
        return key_id

    raise ValueError(
        "Incomplete AWS credentials in environment: access key ID required."
    )


def resolve_access_key() -> str | None:
    if access_key := _first_env(*ACCESS_KEYS):
        return access_key

    raise ValueError(
        "Incomplete AWS credentials in environment: access key ID required."
    )


def resolve_session_token() -> str | None:
    if session_token := _first_env(*SESSION_TOKENS):
        return session_token

    raise ValueError(
        "Incomplete AWS credentials in environment: access key ID required."
    )
