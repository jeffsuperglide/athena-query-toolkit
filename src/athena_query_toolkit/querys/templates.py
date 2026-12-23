"""
Named SQL templates. Each entry is a plain string with `{placeholders}`
filled in by queries/builder.py. Keep templates database-agnostic where
possible; both Athena (Presto/Trino SQL) and most ODBC backends understand
this style, but adjust per-backend if your DNS targets a different dialect.
"""

TEMPLATES = {
    "daily_events_join": """
        SELECT *
        FROM {from_target}
        {joins_sql}
        WHERE {time_column} >= TIMESTAMP '{start}'
          AND {time_column} <  TIMESTAMP '{end}'
        {extra_filters_sql}
        ORDER BY {time_column}
    """,
    "daily_events": """
        SELECT *
        FROM {from_target}
        WHERE {time_column} >= TIMESTAMP '{start}'
          AND {time_column} <  TIMESTAMP '{end}'
        {extra_filters_sql}
        ORDER BY {time_column}
    """,
    "hourly_metrics": """
        SELECT
            date_trunc('hour', {time_column}) AS hour_bucket,
            COUNT(*) AS row_count
        FROM {from_target}
        WHERE {time_column} >= TIMESTAMP '{start}'
          AND {time_column} <  TIMESTAMP '{end}'
        {extra_filters_sql}
        GROUP BY 1
        ORDER BY 1
    """,
    "weekly_rollup": """
        SELECT
            date_trunc('week', {time_column}) AS week_bucket,
            COUNT(*) AS row_count
        FROM {from_target}
        WHERE {time_column} >= TIMESTAMP '{start}'
          AND {time_column} <  TIMESTAMP '{end}'
        {extra_filters_sql}
        GROUP BY 1
        ORDER BY 1
    """,
}


def available_query_names():
    """
    List the available template names.

    Returns
    -------
    list of str
        Sorted keys of `TEMPLATES`.
    """
    return sorted(TEMPLATES.keys())


def available_query_values():
    """
    Return the template registry.

    Returns
    -------
    dict of str to str
        Mapping of template name to SQL template string.
    """
    return TEMPLATES
