"""
Using Rich to render output on the console
"""

import pandas as pd
from rich.console import Console
from rich.table import Table
from rich.text import Text

out = Console()  # data/results -> stdout
err = Console(stderr=True)  # status/errors -> stderr


def _say(message: str, style: str) -> None:
    err.print(Text(message, style=style))


def info(message: str) -> None:
    _say(message, "cyan")


def success(message: str) -> None:
    _say(message, "green")


def warn(message: str) -> None:
    _say(message, "yellow")


def error(message: str) -> None:
    _say(message, "bold red")


def render_df(
    df: pd.DataFrame, title: str | None = None, max_rows: int | None = None
) -> None:
    if df.empty:
        out.print("[yellow]No rows returned.[/yellow]")
        return

    if max_rows:
        df.head(max_rows)

    table = Table(title=title, show_lines=False, header_style="bold cyan")

    for col in df.columns:
        is_num = df[col].dtype.kind in "iufc"
        table.add_column(
            str(col), justify="right" if is_num else "left", overflow="fold"
        )

    for row in df.itertuples(index=False):
        table.add_row(*("" if v is None else str(v) for v in row))

    out.print(table)
