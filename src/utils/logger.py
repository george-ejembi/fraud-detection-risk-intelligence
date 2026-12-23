"""Consistent logging for scripts and modules."""

import logging


def get_logger(name: str) -> logging.Logger:
    """Return a logger with a timestamped format."""
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    return logging.getLogger(name)