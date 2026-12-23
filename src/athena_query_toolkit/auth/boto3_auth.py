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

    Parameters
    ----------
    cfg : AppConfig
        Resolved configuration. Uses ``cfg.athena.aws_profile``, the access
        key / secret / session token, and ``cfg.athena.region``.

    Returns
    -------
    boto3.Session
        A session built from the named profile when ``athena.aws_profile``
        is set (local dev convenience); otherwise from the explicit access
        key, secret key and session token in the config. If none are set,
        boto3's default credential chain applies.
    """
    if cfg.athena.aws_profile:
        return boto3.Session(
            profile_name=cfg.athena.aws_profile,
            region_name=cfg.athena.region,
        )

    return boto3.Session(
        aws_access_key_id=cfg.athena.access_key_id,
        aws_secret_access_key=cfg.athena.secret_access_key,
        aws_session_token=cfg.athena.session_token,
        region_name=cfg.athena.region,
    )


def get_athena_client(cfg: AppConfig):
    """
    Create a boto3 Athena client.

    Parameters
    ----------
    cfg : AppConfig
        Resolved configuration; see `build_boto3_session`.

    Returns
    -------
    botocore.client.BaseClient
        An ``athena`` service client in ``cfg.athena.region``.
    """
    session = build_boto3_session(cfg)

    return session.client("athena", region_name=cfg.athena.region)
