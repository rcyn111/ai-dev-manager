"""All custom exceptions."""

from __future__ import annotations


class AidevError(Exception):
    """Base exception for all aidev errors."""


class PluginLoadError(AidevError):
    """Failed to load a plugin."""


class PluginVersionError(AidevError):
    """Plugin is incompatible with the current framework version."""


class PluginDependencyError(AidevError):
    """Plugin dependency DAG has a cycle or missing dependency."""


class ProviderNotFoundError(AidevError):
    """Requested provider is not installed or registered."""


class PlatformNotFoundError(AidevError):
    """Requested platform bridge is not installed or registered."""


class ConfigError(AidevError):
    """Invalid or missing configuration."""


class ConfigValidationError(ConfigError):
    """Configuration failed schema validation."""


class BackupNotFoundError(AidevError):
    """Requested backup does not exist."""


class RollbackError(AidevError):
    """Rollback operation failed."""


class RepairError(AidevError):
    """Automatic repair failed."""


class MCPError(AidevError):
    """MCP server operation failed."""


class HookError(AidevError):
    """Hook execution failed."""


class ShellError(AidevError):
    """Shell command execution failed."""


class NetworkError(AidevError):
    """Network connectivity check failed."""
