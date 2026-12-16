"""
boto3-based auth/session builder for Athena.

Username/password here are treated as application-level credentials that
you exchange for AWS access (e.g. via a custom STS/federation call, a
Secrets Manager lookup keyed by username, or an internal identity broker).
Swap `_exchange_credentials_for_session` for your real exchange flow.
"""

from __future__ import annotations

import boto3

from athena_query_toolkit.config import AppConfig


def build_boto3_session(cfg: AppConfig) -> boto3.Session:
    """
    Build a boto3 Session for Athena access.

    If `athena.aws_profile` is set, prefer that (local dev convenience).
    Otherwise, fall back to exchanging username/password for credentials.
    """
    if cfg.athena.aws_profile:
        return boto3.Session(
            profile_name=cfg.athena.aws_profile,
            region_name=cfg.athena.region,
        )

    access_key, secret_key, session_token = _exchange_credentials_for_session(cfg)
    return boto3.Session(
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        aws_session_token=session_token,
        region_name=cfg.athena.region,
    )


# def _exchange_credentials_for_session(cfg: AppConfig) -> tuple[str, str, str]:
#     """
#     Placeholder credential exchange.

#     Replace this with your organization's real flow, e.g.:
#       - call an internal auth service with cfg.credentials.username/password
#         and receive temporary AWS creds back
#       - or look up a Secrets Manager secret named after the username
#     """
#     raise NotImplementedError(
#         "Wire up your username/password -> AWS credential exchange here. "
#         "For local/dev use, set athena.aws_profile in config.toml instead."
#     )


def get_athena_client(cfg: AppConfig):
    session = build_boto3_session(cfg)

    return session.client("athena", region_name=cfg.athena.region)
