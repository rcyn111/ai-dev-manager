"""Update service — check and apply updates for self and providers."""

from __future__ import annotations

import json
import logging
import urllib.request

from aidev import __version__
from aidev.core.results import Result
from aidev.utils.shell import run
from aidev.utils.version import compare_versions

logger = logging.getLogger(__name__)

PYPI_URL = "https://pypi.org/pypi/aidev/json"


def check_updates() -> list[dict]:
    """Check for available updates for aidev and all providers."""
    updates: list[dict] = []

    # Check self (aidev) on PyPI
    try:
        req = urllib.request.Request(PYPI_URL, headers={"User-Agent": "aidev"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            latest = data["info"]["version"]
            if compare_versions(latest, __version__) > 0:
                updates.append(
                    {
                        "name": "aidev",
                        "current": __version__,
                        "latest": latest,
                        "type": "self",
                    }
                )
    except Exception as exc:
        logger.warning("Failed to check PyPI for aidev updates: %s", exc)

    # Check providers
    from aidev.core.registry import get_provider_registry

    for provider in get_provider_registry().list_all():
        installed = provider.get_version()
        updates.append(
            {
                "name": provider.name,
                "current": installed or "unknown",
                "latest": installed or "unknown",
                "type": "provider",
            }
        )

    return updates


def update_self(version: str | None = None) -> Result:
    """Update aidev itself via pip. Auto-backup before update."""
    from aidev.services.backup import create_backup

    backup = create_backup(full=False, config_only=True)
    logger.info("Pre-update backup: %s", backup.id)

    spec = f"aidev=={version}" if version else "aidev"
    result = run(["pip", "install", "--upgrade", spec], capture=True, timeout=120)

    if result.success:
        new_version = version or "latest"
        logger.info("Updated aidev to %s (backup: %s)", new_version, backup.id)
        return Result.ok(f"Updated aidev to {new_version}. Backup: {backup.id}", data={"backup_id": backup.id})

    return Result.fail(f"Update failed: {result.stderr[:300]}", data={"backup_id": backup.id})


def update_provider(name: str, all_providers: bool = False) -> Result:
    """Update one or all providers. Auto-backup before update."""
    from aidev.core.registry import get_provider_registry
    from aidev.services.backup import create_backup

    if all_providers:
        providers = get_provider_registry().list_all()
    else:
        try:
            providers = [get_provider_registry().get(name)]
        except Exception:
            return Result.fail(f"Provider '{name}' not found.")

    backup = create_backup(full=False, config_only=True)
    logger.info("Pre-update backup: %s", backup.id)

    results: list = []
    for p in providers:
        logger.info("Updating provider: %s", p.name)
        result = p.update()
        results.append(result)
        if result.success:
            logger.info("  %s updated: %s", p.name, result.message)
        else:
            logger.warning("  %s update skipped: %s", p.name, result.message)

    successes = sum(1 for r in results if r.success)
    return Result.ok(
        f"Updated {successes}/{len(results)} provider(s). Backup: {backup.id}",
        data={"backup_id": backup.id, "results": results},
    )
