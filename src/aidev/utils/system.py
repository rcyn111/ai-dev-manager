"""OS detection and system-information utilities."""

from __future__ import annotations

import platform
import sys
from pathlib import Path


def get_os() -> str:
    return platform.system().lower()  # "darwin", "linux", "windows"


def get_arch() -> str:
    return platform.machine().lower()


def is_macos() -> bool:
    return get_os() == "darwin"


def is_linux() -> bool:
    return get_os() == "linux"


def is_windows() -> bool:
    return get_os() == "windows"


def get_home_dir() -> Path:
    return Path.home()


def get_config_dir() -> Path:
    """Standard config directory per platform."""
    if is_macos():
        return Path.home() / "Library" / "Application Support" / "aidev"
    if is_linux():
        xdg = Path(sys.getenv("XDG_CONFIG_HOME", Path.home() / ".config"))
        return xdg / "aidev"
    return Path.home() / ".aidev"


def get_data_dir() -> Path:
    """Standard data directory per platform."""
    if is_macos():
        return Path.home() / "Library" / "Application Support" / "aidev" / "data"
    if is_linux():
        xdg = Path(sys.getenv("XDG_DATA_HOME", Path.home() / ".local" / "share"))
        return xdg / "aidev"
    return Path.home() / ".aidev" / "data"
