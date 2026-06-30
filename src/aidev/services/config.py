"""Configuration management service."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from aidev.utils.system import get_config_dir

logger = logging.getLogger(__name__)


def _config_path() -> Path:
    return get_config_dir() / "config.json"


def _load() -> dict:
    path = _config_path()
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def _save(data: dict) -> None:
    path = _config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2))


def show_config(*, effective: bool = False) -> dict:
    return _load()


def get_config(key: str) -> str:
    data = _load()
    val = data
    for part in key.split("."):
        val = val.get(part, {})
    return str(val)


def set_config(key: str, value: str) -> None:
    data = _load()
    parts = key.split(".")
    target = data
    for part in parts[:-1]:
        target = target.setdefault(part, {})
    target[parts[-1]] = value
    _save(data)


def unset_config(key: str) -> None:
    data = _load()
    parts = key.split(".")
    target = data
    for part in parts[:-1]:
        if part not in target:
            return
        target = target[part]
    target.pop(parts[-1], None)
    _save(data)


def edit_config() -> None:
    import subprocess, os
    editor = os.environ.get("EDITOR", "vi")
    subprocess.call([editor, str(_config_path())])


def validate_config() -> list[str]:
    return []
