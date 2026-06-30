"""Provider discovery and loading via Python entry points."""

from __future__ import annotations

import logging
import sys
from importlib.metadata import EntryPoint, entry_points

from aidev.core.interfaces import AIProvider

logger = logging.getLogger(__name__)


def discover_providers(group: str = "aidev.providers") -> list[EntryPoint]:
    """Return all entry points registered under a provider group."""
    if sys.version_info >= (3, 12):
        return list(entry_points(group=group))
    return list(entry_points().get(group, []))


def load_provider(ep: EntryPoint) -> AIProvider | None:
    """Load a single provider from its entry point. Returns None on failure."""
    try:
        provider_cls = ep.load()
    except Exception:
        logger.exception("Failed to import provider entry point: %s", ep.name)
        return None

    if not isinstance(provider_cls, type) or not issubclass(provider_cls, AIProvider):
        logger.error("Entry point %s does not implement AIProvider ABC", ep.name)
        return None

    try:
        instance = provider_cls()
    except Exception:
        logger.exception("Failed to instantiate provider: %s", ep.name)
        return None

    logger.info("Provider loaded: %s v%s", instance.name, instance.version)
    return instance


def load_all_providers(group: str = "aidev.providers") -> list[AIProvider]:
    """Discover and load all valid providers."""
    providers: list[AIProvider] = []
    for ep in discover_providers(group):
        provider = load_provider(ep)
        if provider:
            providers.append(provider)
    return providers
