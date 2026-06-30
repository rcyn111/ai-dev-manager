"""Provider and Plugin registries — the central lookup tables."""

from __future__ import annotations

import logging
from collections.abc import Iterator

from aidev.core.exceptions import PlatformNotFoundError, ProviderNotFoundError
from aidev.core.interfaces import AIProvider, Checker, PlatformBridge, Plugin, Repairer

logger = logging.getLogger(__name__)


class ProviderRegistry:
    """Holds all loaded AIProvider instances."""

    def __init__(self) -> None:
        self._providers: dict[str, AIProvider] = {}

    def register(self, provider: AIProvider) -> None:
        logger.debug("Registering provider: %s", provider.name)
        self._providers[provider.name] = provider

    def unregister(self, name: str) -> None:
        self._providers.pop(name, None)

    def get(self, name: str) -> AIProvider:
        try:
            return self._providers[name]
        except KeyError:
            raise ProviderNotFoundError(f"Provider '{name}' not found. Installed: {list(self._providers)}")

    def list_all(self) -> list[AIProvider]:
        return list(self._providers.values())

    def list_names(self) -> list[str]:
        return list(self._providers)

    def __contains__(self, name: str) -> bool:
        return name in self._providers

    def __iter__(self) -> Iterator[AIProvider]:
        return iter(self._providers.values())

    def __len__(self) -> int:
        return len(self._providers)


class PlatformRegistry:
    """Holds all loaded PlatformBridge instances."""

    def __init__(self) -> None:
        self._platforms: dict[str, PlatformBridge] = {}

    def register(self, platform: PlatformBridge) -> None:
        logger.debug("Registering platform: %s", platform.name)
        self._platforms[platform.name] = platform

    def unregister(self, name: str) -> None:
        self._platforms.pop(name, None)

    def get(self, name: str) -> PlatformBridge:
        try:
            return self._platforms[name]
        except KeyError:
            raise PlatformNotFoundError(f"Platform '{name}' not found. Installed: {list(self._platforms)}")

    def list_all(self) -> list[PlatformBridge]:
        return list(self._platforms.values())

    def __contains__(self, name: str) -> bool:
        return name in self._platforms

    def __len__(self) -> int:
        return len(self._platforms)


class CheckerRegistry:
    """Holds all registered Checker instances."""

    def __init__(self) -> None:
        self._checkers: dict[str, Checker] = {}

    def register(self, checker: Checker) -> None:
        self._checkers[checker.name] = checker

    def list_all(self) -> list[Checker]:
        return list(self._checkers.values())


class RepairerRegistry:
    """Holds all registered Repairer instances."""

    def __init__(self) -> None:
        self._repairers: dict[str, Repairer] = {}

    def register(self, repairer: Repairer) -> None:
        self._repairers[repairer.name] = repairer

    def list_all(self) -> list[Repairer]:
        return list(self._repairers.values())


# ---------------------------------------------------------------------------
# Singletons
# ---------------------------------------------------------------------------

_provider_registry: ProviderRegistry | None = None
_platform_registry: PlatformRegistry | None = None
_checker_registry: CheckerRegistry | None = None
_repairer_registry: RepairerRegistry | None = None


def get_provider_registry() -> ProviderRegistry:
    global _provider_registry
    if _provider_registry is None:
        _provider_registry = ProviderRegistry()
    return _provider_registry


def get_platform_registry() -> PlatformRegistry:
    global _platform_registry
    if _platform_registry is None:
        _platform_registry = PlatformRegistry()
    return _platform_registry


def get_checker_registry() -> CheckerRegistry:
    global _checker_registry
    if _checker_registry is None:
        _checker_registry = CheckerRegistry()
    return _checker_registry


def get_repairer_registry() -> RepairerRegistry:
    global _repairer_registry
    if _repairer_registry is None:
        _repairer_registry = RepairerRegistry()
    return _repairer_registry
