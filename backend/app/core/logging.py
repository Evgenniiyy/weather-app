"""Logging setup."""

import logging
import sys


def setup_logging(level: str = "INFO") -> None:
    """Configure root logging once, writing to stdout."""
    logging.basicConfig(
        level=level.upper(),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        stream=sys.stdout,
        force=True,
    )
