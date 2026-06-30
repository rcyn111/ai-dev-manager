"""Shared pytest fixtures."""

from __future__ import annotations

import tempfile
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from aidev.core.events import EventBus
from aidev.core.registry import (
    CheckerRegistry,
    PlatformRegistry,
    ProviderRegistry,
    RepairerRegistry,
)


@pytest.fixture
def temp_dir():
    with tempfile.TemporaryDirectory() as d:
        yield Path(d)


@pytest.fixture
def event_bus():
    return EventBus()


@pytest.fixture
def provider_registry():
    return ProviderRegistry()


@pytest.fixture
def platform_registry():
    return PlatformRegistry()


@pytest.fixture
def checker_registry():
    return CheckerRegistry()


@pytest.fixture
def repairer_registry():
    return RepairerRegistry()


@pytest.fixture
def mock_provider():
    from aidev.core.enums import ProviderStatus

    p = MagicMock()
    p.name = "mock"
    p.get_status.return_value = ProviderStatus.HEALTHY
    p.check_health.return_value = []
    p.get_version.return_value = "1.0.0"
    p.get_cli_path.return_value = None
    p.__class__.get_info.return_value = MagicMock()
    return p
