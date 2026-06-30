"""Plugin discovery and loading via Python entry points."""

from __future__ import annotations

import logging
import sys
from importlib.metadata import EntryPoint, entry_points

from aidev.core.interfaces import Plugin
from aidev.plugins.validator import validate_plugin

logger = logging.getLogger(__name__)


def discover_plugins(group: str = "aidev.plugins") -> list[EntryPoint]:
    """Return all entry points registered under a group."""
    if sys.version_info >= (3, 12):
        return list(entry_points(group=group))
    # Python 3.11 compat
    return list(entry_points().get(group, []))


def load_plugin(ep: EntryPoint) -> Plugin | None:
    """Load a single plugin from its entry point. Returns None on failure."""
    try:
        plugin_cls = ep.load()
    except Exception:
        logger.exception("Failed to import plugin entry point: %s", ep.name)
        return None

    if not issubclass(plugin_cls, Plugin):
        logger.error("Entry point %s does not implement Plugin ABC", ep.name)
        return None

    instance = plugin_cls()
    errors = validate_plugin(instance)
    if errors:
        for err in errors:
            logger.error("Plugin %s validation: %s", ep.name, err)
        return None

    logger.info("Plugin loaded: %s v%s", instance.name, instance.version)
    return instance


def load_all_plugins(group: str = "aidev.plugins") -> list[Plugin]:
    """Discover and load all valid plugins."""
    plugins: list[Plugin] = []
    for ep in discover_plugins(group):
        plugin = load_plugin(ep)
        if plugin:
            plugins.append(plugin)
    return plugins
