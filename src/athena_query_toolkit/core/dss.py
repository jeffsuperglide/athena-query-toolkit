"""
DSS methods to handle writting to HEC-DSS files
"""

from pathlib import Path

import pandas as pd
from hecdss.dss_type import DssType
from hecdss.hecdss import HecDss, IrregularTimeSeries, RegularTimeSeries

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
    dssfile: Path | str,
    data: pd.DataFrame,
):
    dssfile = Path(dssfile).expanduser().as_posix()

    df = data.copy()

    time_col = cfg.query.time_column
    val_col = cfg.dss.value_column

    df[time_col] = pd.to_datetime(df[time_col])
    df = df.set_index(time_col).sort_index()

    times = df[time_col].to_list()
    values = df[val_col].astype(float).tolist()

    tsc = RegularTimeSeries()
    if cfg.dss.irregular_ts:
        tsc = IrregularTimeSeries()

    tsc.id = cfg.dss.pathname
    tsc.times = times
    tsc.values = values  # type: ignore
    tsc.units = cfg.dss.units
    tsc.data_type = cfg.dss.units

    with HecDss(dssfile) as dss:
        dss.put(tsc)
