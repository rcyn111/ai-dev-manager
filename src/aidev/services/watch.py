"""Watch bridge service."""

from __future__ import annotations


def watch_status() -> dict:
    return {"connected": False, "paired": False}


def pair_watch() -> None:
    pass


def unpair_watch() -> None:
    pass


def install_companion() -> None:
    pass


def watch_logs() -> list[str]:
    return ["No watch logs available."]
