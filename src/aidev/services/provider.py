"""Provider lifecycle service."""

from __future__ import annotations

import logging

from aidev.core.objects import ProviderInfo
from aidev.core.registry import get_provider_registry
from aidev.core.results import Result

logger = logging.getLogger(__name__)


def list_providers() -> list[ProviderInfo]:
    return [p.__class__.get_info() for p in get_provider_registry().list_all()]


def add_provider(name: str, version: str | None = None) -> Result:
    registry = get_provider_registry()
    if name in registry:
        return Result.fail(f"Provider '{name}' is already installed.")
    return Result.fail(f"Provider '{name}' not found. Available: {registry.list_names()}")


def remove_provider(name: str) -> None:
    get_provider_registry().unregister(name)


def enable_provider(name: str) -> None:
    logger.info("Enabling provider: %s", name)


def disable_provider(name: str) -> None:
    logger.info("Disabling provider: %s", name)


def get_provider_info(name: str) -> ProviderInfo:
    return get_provider_registry().get(name).__class__.get_info()
