import json
import logging
import pprint
from typing import Any


SAMPLE_OUTPUT_BEGIN = "TERMHUB_SAMPLE_OUTPUT_BEGIN"
SAMPLE_OUTPUT_END = "TERMHUB_SAMPLE_OUTPUT_END"


def sample_data(value: Any) -> Any:
    """Convert generated client models into plain data for sample files."""
    if isinstance(value, bytes):
        return f"<{len(value)} bytes>"

    if hasattr(value, "to_dict") and callable(value.to_dict):
        return sample_data(value.to_dict())

    if isinstance(value, dict):
        return {key: sample_data(item) for key, item in value.items()}

    if isinstance(value, (list, tuple, set)):
        return [sample_data(item) for item in value]

    return value


def format_sample(value: Any) -> str:
    """Pretty-print sample payloads while preserving simple text summaries."""
    data = sample_data(value)
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except json.JSONDecodeError:
            return data

    try:
        return json.dumps(data, indent=2, default=str)
    except TypeError:
        return pprint.pformat(data, width=120)


def log_sample(logger: logging.Logger, label: str, response: Any) -> None:
    """Emit sample output in a block the README-driven runner can capture."""
    logger.info("%s sample output captured.", label)
    print(f"{SAMPLE_OUTPUT_BEGIN} {label}")
    print(format_sample(response))
    print(SAMPLE_OUTPUT_END)
