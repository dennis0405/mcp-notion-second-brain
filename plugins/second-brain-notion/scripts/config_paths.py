from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


CONFIG_ENV_VAR = "SECOND_BRAIN_CONFIG"
DEFAULT_CONFIG_DIR = Path("~/.config/second-brain-notion").expanduser()
DEFAULT_CONFIG_FILE = "config.json"


def default_config_path() -> Path:
    override = os.environ.get(CONFIG_ENV_VAR)
    if override:
        return Path(override).expanduser()
    return DEFAULT_CONFIG_DIR / DEFAULT_CONFIG_FILE


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    config_path = Path(path).expanduser() if path else default_config_path()
    with config_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_config(
    config: dict[str, Any],
    *,
    path: str | Path | None = None,
    overwrite: bool = False,
) -> Path:
    config_path = Path(path).expanduser() if path else default_config_path()
    if config_path.exists() and not overwrite:
        raise FileExistsError(f"config already exists: {config_path}")
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with config_path.open("w", encoding="utf-8") as handle:
        json.dump(config, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
    return config_path
