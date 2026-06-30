"""Main CLI entry point built with Typer."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated, Optional

import typer

from aidev import __version__

app = typer.Typer(
    name="aidev",
    help="AI Development Environment Manager — manage all your AI coding tools.",
    no_args_is_help=True,
)


# ---------------------------------------------------------------------------
# Version callback
# ---------------------------------------------------------------------------

def version_callback(value: bool) -> None:
    if value:
        typer.echo(f"aidev v{__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        Optional[bool],
        typer.Option("--version", "-V", callback=version_callback, is_eager=True, help="Show version and exit."),
    ] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v", help="Enable verbose output.")] = False,
    profile: Annotated[str | None, typer.Option("--profile", "-p", help="Environment profile to use.")] = None,
) -> None:
    """AI Development Environment Manager."""
    from aidev.utils.logging import setup_logging

    setup_logging(level="DEBUG" if verbose else "INFO")
    _bootstrap_providers()


def _bootstrap_providers() -> None:
    """Load all providers, checkers, and repairers from entry points at startup."""
    import logging

    logger = logging.getLogger(__name__)

    # Load providers
    from aidev.providers.loader import load_all_providers
    from aidev.core.registry import get_provider_registry

    registry = get_provider_registry()
    for provider in load_all_providers():
        registry.register(provider)
        logger.debug("Provider registered: %s", provider.name)

    # Load checkers and repairers
    from aidev.core.registry import get_checker_registry, get_repairer_registry
    from aidev.providers.checker_discovery import discover_checkers, discover_repairers

    for checker in discover_checkers():
        get_checker_registry().register(checker)
        logger.debug("Checker registered: %s", checker.name)
    for repairer in discover_repairers():
        get_repairer_registry().register(repairer)
        logger.debug("Repairer registered: %s", repairer.name)


# ---------------------------------------------------------------------------
# Import and register command groups
# ---------------------------------------------------------------------------


def _register_commands() -> None:
    from aidev.commands import (
        agent,
        backup,
        config,
        doctor,
        hook,
        init,
        mcp,
        plugin,
        provider,
        repair,
        rollback,
        skill,
        status,
        sync,
        update,
        watch,
    )

    app.add_typer(init.app, name="init", help="Bootstrap a new AI dev environment.")
    app.add_typer(doctor.app, name="doctor", help="Run health checks across all components.")
    app.add_typer(repair.app, name="repair", help="Auto-repair broken configurations.")
    app.add_typer(status.app, name="status", help="Show current environment state.")
    app.add_typer(backup.app, name="backup", help="Backup and restore environment state.")
    app.add_typer(rollback.app, name="rollback", help="Rollback to previous state.")
    app.add_typer(update.app, name="update", help="Update components.")
    app.add_typer(provider.app, name="provider", help="Manage AI providers.")
    app.add_typer(mcp.app, name="mcp", help="Manage MCP servers.")
    app.add_typer(plugin.app, name="plugin", help="Manage plugins.")
    app.add_typer(hook.app, name="hook", help="Manage hooks.")
    app.add_typer(agent.app, name="agent", help="Manage agents.")
    app.add_typer(skill.app, name="skill", help="Manage skills.")
    app.add_typer(config.app, name="config", help="Manage aidev configuration.")
    app.add_typer(watch.app, name="watch", help="Manage watch bridges.")
    app.add_typer(sync.app, name="sync", help="Cross-device sync.")


_register_commands()


def entrypoint() -> None:
    """Thin wrapper so setuptools console_scripts can call this."""
    app()
