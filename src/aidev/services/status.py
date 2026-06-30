"""Environment status service."""

from __future__ import annotations

import logging

from aidev.core.registry import get_provider_registry, get_platform_registry

logger = logging.getLogger(__name__)


def get_status(*, provider: str | None = None) -> dict:
    """Return a snapshot of all component statuses."""
    result: dict = {"providers": {}, "platforms": {}}

    providers = get_provider_registry().list_all()
    if provider:
        providers = [p for p in providers if p.name == provider]

    for p in providers:
        result["providers"][p.name] = {
            "version": p.get_version(),
            "status": p.get_status().value,
            "path": str(p.get_cli_path()) if p.get_cli_path() else None,
        }

    for pf in get_platform_registry().list_all():
        result["platforms"][pf.name] = {
            "status": pf.get_status().value,
            "connected": pf.get_status().value == "connected",
        }

    return result
