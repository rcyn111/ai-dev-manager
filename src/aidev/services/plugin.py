"""Plugin lifecycle service."""

from __future__ import annotations

import logging

from aidev.core.objects import PluginInfo

logger = logging.getLogger(__name__)


def list_plugins() -> list[PluginInfo]:
    return []


def install_plugin(name: str, path: str | None = None) -> None:
    logger.info("Installing plugin: %s (path=%s)", name, path)


def uninstall_plugin(name: str) -> None:
    logger.info("Uninstalling plugin: %s", name)


def enable_plugin(name: str) -> None:
    logger.info("Enabling plugin: %s", name)


def disable_plugin(name: str) -> None:
    logger.info("Disabling plugin: %s", name)


def search_plugins(query: str) -> list[str]:
    return [f"No results for '{query}'"]
