"""
DSS methods to handle writting to HEC-DSS files
"""

import pandas as pd
from hecdss.dss_type import DssType

from athena_query_toolkit.config import AppConfig


def is_irregular_pathname(pathname: str) -> bool:
    """
    True if the E part (time interval) is an irregular interval, e.g. 'IR-DAY'.
    """

    parts = pathname.split("/")[1:-1]  # A..F
    return parts[4].strip().upper().startswith("IR")


def validate_dss_pathname(path: str, fix: bool = False):
    """
    Validate a HEC-DSS pathname: /A/B/C/D/E/F/
    Returns (is_valid, result), where result is the (possibly fixed) pathname
    if valid, or an error message if not.
    """

    if not isinstance(path, str) or not path.strip():
        return False, "Pathname is empty or not a string."

    p = path.strip()

    # Missing leading/trailing slash
    if not p.startswith("/") or not p.endswith("/"):
        if fix:
            if not p.startswith("/"):
                p = "/" + p
            if not p.endswith("/"):
                p = p + "/"
        else:
            problems = []
            if not p.startswith("/"):
                problems.append("missing leading '/'")
            if not p.endswith("/"):
                problems.append("missing trailing '/'")
            return False, "Invalid pathname: " + " and ".join(problems) + "."

    # Split into parts: '/A/B/C//E/F/' -> ['', 'A','B','C','','E','F','']
    parts = p.split("/")
    inner = parts[1:-1]  # drop the empty strings at both ends

    if len(inner) != 6:
        return False, (
            f"Invalid pathname: expected 6 parts (A-F), " f"found {len(inner)}."
        )

    return True, p


def to_dss(
    cfg: AppConfig,
    dssfile: str,
    pathname: str,
    units: str | None,
    dtype: DssType | None,
    data: pd.DataFrame,
    irregular_ts: bool,
):
    pass
