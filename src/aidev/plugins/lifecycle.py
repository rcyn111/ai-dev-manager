"""Plugin lifecycle manager: install / uninstall / enable / disable."""

from __future__ import annotations

import logging

from aidev.core.interfaces import Plugin

logger = logging.getLogger(__name__)


def install_plugin(plugin: Plugin) -> None:
    """Install a plugin: load it and (if default) enable it."""
    plugin.on_load()
    # By default, plugins are enabled on install
    enable_plugin(plugin)


def uninstall_plugin(plugin: Plugin) -> None:
    """Uninstall: disable then unload."""
    disable_plugin(plugin)
    plugin.on_unload()


def enable_plugin(plugin: Plugin) -> None:
    logger.info("Enabling plugin: %s", plugin.name)
    plugin.on_enable()


def disable_plugin(plugin: Plugin) -> None:
    logger.info("Disabling plugin: %s", plugin.name)
    plugin.on_disable()
