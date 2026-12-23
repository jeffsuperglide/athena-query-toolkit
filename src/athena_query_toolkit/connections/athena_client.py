"""
Athena query execution via boto3, with polling and result-to-DataFrame
conversion.
"""

from __future__ import annotations

import time

import pandas as pd

from athena_query_toolkit.auth.boto3_auth import get_athena_client
from athena_query_toolkit.config import AppConfig
from athena_query_toolkit.utils.logging import get_logger

logger = get_logger(__name__)

POLL_INTERVAL_SECONDS = 1.5
TERMINAL_STATES = {"SUCCEEDED", "FAILED", "CANCELLED"}


class AthenaQueryError(RuntimeError):
    """Raised when an Athena query fails, is cancelled, or times out."""


def run_athena_query(
    cfg: AppConfig, sql: str, timeout_seconds: int = 300
) -> pd.DataFrame:
    """
    Execute SQL against Athena and return the results.

    Parameters
    ----------
    cfg : AppConfig
        Resolved configuration (database, workgroup, S3 output location and
        AWS credentials).
    sql : str
        SQL statement to execute.
    timeout_seconds : int, default 300
        Maximum time to wait for the query to reach a terminal state.

    Returns
    -------
    pandas.DataFrame
        Query results. Values are returned as strings (Athena's
        ``VarCharValue``), or ``None`` for nulls.

    Raises
    ------
    AthenaQueryError
        If the query does not succeed or the timeout is exceeded.
    """
    client = get_athena_client(cfg)

    logger.debug("Starting Athena query execution")
    start_resp = client.start_query_execution(
        QueryString=sql,
        QueryExecutionContext={"Database": cfg.athena.database},
        WorkGroup=cfg.athena.workgroup,
        ResultConfiguration={"OutputLocation": cfg.athena.s3_output_location},
    )
    query_execution_id = start_resp["QueryExecutionId"]

    state = _wait_for_completion(client, query_execution_id, timeout_seconds)
    if state != "SUCCEEDED":
        detail = client.get_query_execution(QueryExecutionId=query_execution_id)
        reason = detail["QueryExecution"]["Status"].get("StateChangeReason", "unknown")
        raise AthenaQueryError(f"Athena query {state}: {reason}")

    return _fetch_results_as_dataframe(client, query_execution_id)


def _wait_for_completion(client, query_execution_id: str, timeout_seconds: int) -> str:
    """
    Poll Athena until the query reaches a terminal state.

    Parameters
    ----------
    client : botocore.client.BaseClient
        Athena client.
    query_execution_id : str
        ID returned by ``start_query_execution``.
    timeout_seconds : int
        Maximum seconds to poll, counted in `POLL_INTERVAL_SECONDS` steps.

    Returns
    -------
    str
        Final state: ``SUCCEEDED``, ``FAILED`` or ``CANCELLED``.

    Raises
    ------
    AthenaQueryError
        If no terminal state is reached before the timeout.
    """
    elapsed = 0.0
    while elapsed < timeout_seconds:
        resp = client.get_query_execution(QueryExecutionId=query_execution_id)
        state = resp["QueryExecution"]["Status"]["State"]
        if state in TERMINAL_STATES:
            return state
        time.sleep(POLL_INTERVAL_SECONDS)
        elapsed += POLL_INTERVAL_SECONDS
    raise AthenaQueryError(f"Athena query timed out after {timeout_seconds}s")


def _fetch_results_as_dataframe(client, query_execution_id: str) -> pd.DataFrame:
    """
    Page through Athena results and build a DataFrame.

    Parameters
    ----------
    client : botocore.client.BaseClient
        Athena client.
    query_execution_id : str
        ID of a succeeded query execution.

    Returns
    -------
    pandas.DataFrame
        One column per result column (using the column label). The header
        row Athena includes on the first page is dropped.
    """
    paginator = client.get_paginator("get_query_results")
    rows = []
    columns = []

    for page_num, page in enumerate(
        paginator.paginate(QueryExecutionId=query_execution_id)
    ):
        result_set = page["ResultSet"]
        if page_num == 0:
            columns = [
                col["Label"] for col in result_set["ResultSetMetadata"]["ColumnInfo"]
            ]
            data_rows = result_set["Rows"][1:]  # skip header row
        else:
            data_rows = result_set["Rows"]

        for row in data_rows:
            rows.append([field.get("VarCharValue") for field in row["Data"]])

    return pd.DataFrame(rows, columns=columns)
