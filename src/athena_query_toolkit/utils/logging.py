"""Centralized logger configuration."""

from __future__ import annotations

import logging

from rich.console import Console
from rich.logging import RichHandler

console = Console()  # share with Progress bars, etc.

_CONFIGURED = False


def configure_logging(level: str = "INFO", logfile: str | None = None) -> None:
    """
    Configure root logging with a Rich console handler.

    Parameters
    ----------
    level : str, default "INFO"
        Logging level name.
    logfile : str, optional
        If given, also write plain-text log lines to this file.

    Notes
    -----
    Handlers are installed once per process. Later calls only update the
    root logger level and ignore ``logfile``.
    """
    global _CONFIGURED

    if _CONFIGURED:
        logging.getLogger().setLevel(level)
        return

    formatter_message = "%(asctime)s %(levelname)s %(name)s: %(message)s"

    handlers: list[logging.Handler] = [
        RichHandler(console=console, rich_tracebacks=True, show_path=True)
    ]

    if logfile:
        fh = logging.FileHandler(logfile)
        fh.setFormatter(logging.Formatter(formatter_message))
        handlers.append(fh)

    logging.basicConfig(
        level=level,
        format=formatter_message,
        datefmt="[%X]",
        handlers=handlers,
        force=True,
    )

    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger.

    Parameters
    ----------
    name : str
        Logger name, typically ``__name__``.

    Returns
    -------
    logging.Logger
    """
    return logging.getLogger(name)
