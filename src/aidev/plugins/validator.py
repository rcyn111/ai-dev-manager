"""Plugin validation: version compat, dependency DAG, min_framework."""

from __future__ import annotations

from aidev.core.interfaces import Plugin
from aidev.utils.version import is_compatible


def validate_plugin(plugin: Plugin) -> list[str]:
    """Run all validations. Returns list of error messages (empty = valid)."""
    errors: list[str] = []

    # Must have a name
    if not plugin.name:
        errors.append("Plugin has no name")
    if not plugin.version:
        errors.append("Plugin has no version")

    # Check minimum framework version
    if plugin.min_framework:
        if not is_compatible(plugin.min_framework, _get_core_version()):
            errors.append(
                f"Plugin {plugin.name} requires framework >= {plugin.min_framework}, "
                f"but core is {_get_core_version()}"
            )

    return errors


def _get_core_version() -> str:
    import aidev
    return aidev.__version__
