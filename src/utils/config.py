"""Project configuration loading."""

from pathlib import Path
from typing import Any

import yaml


def load_config(path: str | Path = "configs/config.yaml") -> dict[str, Any]:
    """Read the YAML configuration file."""
    with open(path, encoding="utf-8") as handle:
        return yaml.safe_load(handle)