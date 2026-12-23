"""
DSS methods to handle writing to HEC-DSS files.
"""

from pathlib import Path

import pandas as pd
from hecdss.hecdss import HecDss, IrregularTimeSeries, RegularTimeSeries


def is_irregular_pathname(pathname: str) -> bool:
    """
    Check whether a pathname describes an irregular time series.

    Parameters
    ----------
    pathname : str
        HEC-DSS pathname ``/A/B/C/D/E/F/``.

    Returns
    -------
    bool
        True if the E part (time interval) starts with ``IR``, e.g.
        ``IR-DAY``.
    """

    parts = pathname.split("/")[1:-1]  # A..F
    return parts[4].strip().upper().startswith("IR")


def validate_dss_pathname(path: str, fix: bool = False):
    """
    Validate a HEC-DSS pathname of the form ``/A/B/C/D/E/F/``.

    Parameters
    ----------
    path : str
        Pathname to validate.
    fix : bool, default False
        If True, add a missing leading or trailing slash instead of
        reporting it as an error.

    Returns
    -------
    tuple of (bool, str)
        ``(is_valid, result)``. ``result`` is the (possibly fixed) pathname
        when valid, or an error message when not.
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
    dssfile: Path | str,
    data: pd.DataFrame,
    time_column: str,
    value_column: str,
    irregular: bool,
    dss_pathname: str,
    dss_units: str,
    dss_dtype: str,
):
    """
    Write one column of a DataFrame to a HEC-DSS file as a time series.

    Parameters
    ----------
    dssfile : pathlib.Path or str
        Destination DSS file. ``~`` is expanded.
    data : pandas.DataFrame
        Source data. It is copied, not modified.
    time_column : str
        Column holding timestamps. Values are converted with
        ``pandas.to_datetime``.
    value_column : str
        Column holding values. Values are cast to float.
    irregular : bool
        If True, write an irregular time series; otherwise a regular one.
    dss_pathname : str
        HEC-DSS pathname used as the record ID.
    dss_units : str
        Units of the values, e.g. ``"cfs"``.
    dss_dtype : str
        HEC-DSS data type, e.g. ``"INST-VAL"``.
    """
    dssfile = Path(dssfile).expanduser().as_posix()

    df = data.copy()

    df[time_column] = pd.to_datetime(df[time_column])
    # df = df.set_index(time_column).sort_index()

    times = df[time_column].to_list()
    values = df[value_column].astype(float).tolist()

    tsc = RegularTimeSeries()
    if irregular:
        tsc = IrregularTimeSeries()

    tsc.id = dss_pathname
    tsc.times = times
    tsc.values = values  # type: ignore
    tsc.units = dss_units
    tsc.data_type = dss_dtype

    with HecDss(dssfile) as dss:
        dss.put(tsc)
