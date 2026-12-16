"""Centralized logger configuration."""

from __future__ import annotations

import logging

from rich.console import Console
from rich.logging import RichHandler

console = Console()  # share with Progress bars, etc.

_CONFIGURED = False


def configure_logging(level: str = "INFO", logfile: str | None = None) -> None:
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
    return logging.getLogger(name)
