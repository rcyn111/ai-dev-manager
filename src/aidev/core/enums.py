"""All enums used across the project."""

from __future__ import annotations

from enum import Enum, auto


class Severity(int, Enum):
    """Health check severity. Values are ordered so higher = worse."""

    OK = 0
    WARNING = 1
    ERROR = 2
    FATAL = 3


class ProviderStatus(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    DOWN = "down"
    NOT_INSTALLED = "not_installed"


class PlatformStatus(str, Enum):
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    PAIRING = "pairing"
    ERROR = "error"


class EnvironmentStatus(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    BROKEN = "broken"
    UNKNOWN = "unknown"


class MCPStatus(str, Enum):
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    ERROR = "error"
    UNKNOWN = "unknown"


class BackupType(str, Enum):
    FULL = "full"
    CONFIG_ONLY = "config_only"


class ConfigSource(str, Enum):
    DEFAULT = "default"
    USER = "user"
    PROJECT = "project"
    ENV = "env"


class Capability(str, Enum):
    """Capabilities an AI provider MAY support."""

    CHAT = "chat"
    CODE_GEN = "code_gen"
    CODE_REVIEW = "code_review"
    AGENT = "agent"
    MCP_CLIENT = "mcp_client"
    MCP_SERVER = "mcp_server"
    SKILL = "skill"
    HOOK = "hook"
    WATCH = "watch"
    SELF_UPDATE = "self_update"


class PlatformCapability(str, Enum):
    BUILD = "build"
    DEPLOY = "deploy"
    PREVIEW = "preview"
    DEBUG = "debug"
    PROFILE = "profile"
