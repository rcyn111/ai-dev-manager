"""Abstract base classes for all pluggable components."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Generic, TypeVar

from aidev.core.enums import Capability, PlatformCapability, PlatformStatus, ProviderStatus
from aidev.core.objects import CheckResult, PlatformInfo, ProviderInfo
from aidev.core.results import RepairResult, Result, UpdateResult, ValidationError

# ---------------------------------------------------------------------------
# AI Provider
# ---------------------------------------------------------------------------


class AIProvider(ABC):
    """Interface every AI coding tool must implement."""

    # -- class attributes (override in subclasses) --

    name: str = ""
    display_name: str = ""
    version: str = "0.0.0"
    homepage: str = ""
    description: str = ""
    capabilities: set[Capability] = set()

    # -- identification --

    @classmethod
    def get_info(cls) -> ProviderInfo:
        return ProviderInfo(name=cls.name, version=cls.version, config_schema=cls.get_config_schema())

    # -- health --

    @abstractmethod
    def check_health(self) -> list[CheckResult]:
        ...

    # -- config --

    @classmethod
    @abstractmethod
    def get_config_schema(cls) -> dict[str, Any]:
        ...

    @abstractmethod
    def validate_config(self, config: dict[str, Any]) -> list[ValidationError]:
        ...

    # -- lifecycle --

    @abstractmethod
    def install(self) -> Result:
        ...

    @abstractmethod
    def uninstall(self) -> Result:
        ...

    @abstractmethod
    def update(self, version: str | None = None) -> UpdateResult:
        ...

    def rollback(self) -> Result:
        return Result(success=False, message=f"{self.name} does not support rollback.")

    # -- runtime --

    @abstractmethod
    def get_status(self) -> ProviderStatus:
        ...

    @abstractmethod
    def get_cli_path(self) -> Path | None:
        ...

    @abstractmethod
    def get_version(self) -> str | None:
        ...


# ---------------------------------------------------------------------------
# Platform Bridge
# ---------------------------------------------------------------------------


class PlatformBridge(ABC):
    """Interface every platform / OS integration must implement."""

    name: str = ""

    @classmethod
    def get_info(cls) -> PlatformInfo:
        return PlatformInfo(name=cls.name, version="0.0.0")

    @abstractmethod
    def check_health(self) -> list[CheckResult]:
        ...

    @abstractmethod
    def connect(self) -> Result:
        ...

    @abstractmethod
    def disconnect(self) -> Result:
        ...

    @abstractmethod
    def get_status(self) -> PlatformStatus:
        ...

    def get_capabilities(self) -> set[PlatformCapability]:
        return set()


# ---------------------------------------------------------------------------
# Plugin
# ---------------------------------------------------------------------------


class Plugin(ABC):
    """Interface for all installable plugins."""

    name: str = ""
    version: str = "0.0.0"
    dependencies: list[str] = []
    min_framework: str = "1.0.0"
    plugin_type: str = "generic"

    def on_load(self) -> None:
        """Called when the plugin is imported / discovered."""

    def on_unload(self) -> None:
        """Called when the plugin is removed."""

    def on_enable(self) -> None:
        """Called when the plugin is enabled."""

    def on_disable(self) -> None:
        """Called when the plugin is disabled."""


# ---------------------------------------------------------------------------
# Checker
# ---------------------------------------------------------------------------


class Checker(ABC):
    """A single health check that can be run independently."""

    name: str = ""

    @abstractmethod
    def check(self) -> CheckResult:
        ...

    def can_repair(self, result: CheckResult) -> bool:
        return result.repairable


# ---------------------------------------------------------------------------
# Repairer
# ---------------------------------------------------------------------------


class Repairer(ABC):
    """A strategy that attempts to fix a failed check."""

    name: str = ""

    @abstractmethod
    def repair(self, result: CheckResult) -> RepairResult:
        ...

    @abstractmethod
    def dry_run(self, result: CheckResult) -> list[str]:
        """Return what WOULD be done without actually doing it."""
        ...


# ---------------------------------------------------------------------------
# Repository
# ---------------------------------------------------------------------------

T = TypeVar("T")


class Repository(ABC, Generic[T]):
    """Generic persistence interface."""

    @abstractmethod
    def get(self, id: str) -> T | None:
        ...

    @abstractmethod
    def list(self, **filters: Any) -> list[T]:
        ...

    @abstractmethod
    def save(self, entity: T) -> None:
        ...

    @abstractmethod
    def delete(self, id: str) -> None:
        ...

    @abstractmethod
    def exists(self, id: str) -> bool:
        ...
