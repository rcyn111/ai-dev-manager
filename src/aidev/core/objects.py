"""Domain objects — pure dataclasses with no behavior."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from aidev.core.enums import (
    BackupType,
    ConfigSource,
    EnvironmentStatus,
    MCPStatus,
    PlatformStatus,
    ProviderStatus,
    Severity,
)


# ---------------------------------------------------------------------------
# Environment
# ---------------------------------------------------------------------------

@dataclass
class ProviderInfo:
    """Lightweight snapshot of an installed AI provider."""

    name: str
    version: str
    enabled: bool = True
    status: ProviderStatus = ProviderStatus.NOT_INSTALLED
    config_schema: dict[str, Any] = field(default_factory=dict)


@dataclass
class PlatformInfo:
    """Lightweight snapshot of a platform bridge."""

    name: str
    version: str
    connected: bool = False
    status: PlatformStatus = PlatformStatus.DISCONNECTED


@dataclass
class PluginInfo:
    """Lightweight snapshot of an installed plugin."""

    name: str
    version: str
    enabled: bool = True
    plugin_type: str = ""


@dataclass
class Environment:
    """Top-level representation of a developer's AI environment."""

    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    name: str = ""
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    config_path: Path = field(default_factory=Path)
    providers: list[ProviderInfo] = field(default_factory=list)
    platforms: list[PlatformInfo] = field(default_factory=list)
    plugins: list[PluginInfo] = field(default_factory=list)
    status: EnvironmentStatus = EnvironmentStatus.UNKNOWN


# ---------------------------------------------------------------------------
# Health & Check Results
# ---------------------------------------------------------------------------

@dataclass
class CheckResult:
    """A single health check outcome."""

    checker_name: str
    component: str
    severity: Severity
    passed: bool
    message: str = ""
    suggestion: str | None = None
    repairable: bool = False


@dataclass
class HealthReport:
    """Aggregated result of running all health checkers."""

    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    overall: Severity = Severity.OK
    checks: list[CheckResult] = field(default_factory=list)
    summary: str = ""

    @property
    def passed(self) -> bool:
        return self.overall in (Severity.OK,)


@dataclass
class RepairResult:
    """Outcome of a repair attempt."""

    checker_name: str
    success: bool
    message: str
    repaired_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


# ---------------------------------------------------------------------------
# Backup & Rollback
# ---------------------------------------------------------------------------

@dataclass
class Backup:
    """A snapshot of environment state."""

    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    type: BackupType = BackupType.FULL
    path: Path = field(default_factory=Path)
    size_bytes: int = 0
    checksum: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RollbackPoint:
    """A point-in-time snapshot created automatically before mutations."""

    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    operation: str = ""
    snapshot: Backup | None = None
    reverted: bool = False


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

@dataclass
class ConfigNode:
    """A single configuration key-value pair with metadata."""

    path: str
    value: Any
    source: ConfigSource = ConfigSource.DEFAULT
    schema_type: str = "string"


# ---------------------------------------------------------------------------
# MCP
# ---------------------------------------------------------------------------

@dataclass
class MCPServer:
    """Representation of an MCP server instance."""

    name: str
    command: str
    args: list[str] = field(default_factory=list)
    env: dict[str, str] = field(default_factory=dict)
    port: int | None = None
    pid: int | None = None
    status: MCPStatus = MCPStatus.STOPPED
    auto_start: bool = False


# ---------------------------------------------------------------------------
# Hooks
# ---------------------------------------------------------------------------

@dataclass
class Hook:
    """A registered hook — script triggered on an event."""

    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    event: str = ""
    script_path: Path = field(default_factory=Path)
    enabled: bool = True
    priority: int = 100
    timeout_seconds: int = 30


# ---------------------------------------------------------------------------
# Events
# ---------------------------------------------------------------------------

@dataclass
class Event:
    """A message on the EventBus."""

    type: str
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    source: str = ""
