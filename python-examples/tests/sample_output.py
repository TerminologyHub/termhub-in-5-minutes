import logging
from typing import Any


def log_sample(logger: logging.Logger, label: str, response: Any) -> None:
    """Write a consistent sample-output line for README-driven pytest runs."""
    logger.info("%s sample output: %s", label, response)
