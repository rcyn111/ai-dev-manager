"""ClaudeProvider — manages Claude Code CLI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from aidev.core.enums import Capability, ProviderStatus, Severity
from aidev.core.interfaces import AIProvider
from aidev.core.objects import CheckResult
from aidev.core.results import Result, UpdateResult, ValidationError
from aidev.providers.claude.constants import CLAUDE_CLI_NAME, CLAUDE_CONFIG_DIR, CLAUDE_SETTINGS_FILE
from aidev.utils.network import check_http_endpoint
from aidev.utils.shell import find_executable, run
from aidev.utils.system import get_home_dir


class ClaudeProvider(AIProvider):
    name = "claude"
    display_name = "Claude Code"
    version = "0.0.0"
    homepage = "https://claude.ai"
    description = "Anthropic's CLI coding assistant"
    capabilities = {
        Capability.CHAT,
        Capability.CODE_GEN,
        Capability.CODE_REVIEW,
        Capability.AGENT,
        Capability.MCP_CLIENT,
        Capability.SKILL,
        Capability.HOOK,
    }

    # -- config ----------------------------------------------------------

    @classmethod
    def get_config_schema(cls) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "api_key": {"type": "string", "description": "Anthropic API key"},
                "model": {"type": "string", "default": "claude-sonnet-4-6"},
                "oauth_token": {"type": "string", "description": "OAuth token (preferred over api_key)"},
            },
        }

    def validate_config(self, config: dict[str, Any]) -> list[ValidationError]:
        errors: list[ValidationError] = []
        if not config.get("api_key") and not config.get("oauth_token"):
            errors.append(
                ValidationError(field="api_key", message="Either api_key or oauth_token is required", code="missing_auth")
            )
        return errors

    # -- health ----------------------------------------------------------

    def check_health(self) -> list[CheckResult]:
        results: list[CheckResult] = []

        # --- 1. Binary presence ---
        cli = find_executable(CLAUDE_CLI_NAME)
        if not cli:
            results.append(
                CheckResult(
                    checker_name="claude_binary",
                    component="claude",
                    severity=Severity.ERROR,
                    passed=False,
                    message=f"{CLAUDE_CLI_NAME} not found in PATH",
                    suggestion="Run: npm install -g @anthropic-ai/claude-code",
                    repairable=True,
                )
            )
            # Cannot run further checks without binary
            results.append(
                CheckResult(
                    checker_name="claude_version",
                    component="claude",
                    severity=Severity.WARNING,
                    passed=False,
                    message="Skipped (binary not found)",
                    repairable=False,
                )
            )
            return results

        results.append(
            CheckResult(
                checker_name="claude_binary",
                component="claude",
                severity=Severity.OK,
                passed=True,
                message=f"Found: {cli}",
            )
        )

        # --- 2. Version ---
        ver_result = run([CLAUDE_CLI_NAME, "--version"], capture=True)
        version_str = ver_result.stdout.strip() if ver_result.success else ""
        results.append(
            CheckResult(
                checker_name="claude_version",
                component="claude",
                severity=Severity.OK if version_str else Severity.WARNING,
                passed=bool(version_str),
                message=version_str if version_str else "Could not determine version",
                suggestion=None if version_str else "Try running `claude` once",
                repairable=False,
            )
        )

        # --- 3. Config directory ---
        config_file = get_home_dir() / CLAUDE_CONFIG_DIR / CLAUDE_SETTINGS_FILE
        config_ok = config_file.is_file()
        results.append(
            CheckResult(
                checker_name="claude_config",
                component="claude",
                severity=Severity.OK if config_ok else Severity.WARNING,
                passed=config_ok,
                message=f"Config: {config_file}" if config_ok else f"No settings.json at {config_file}",
                suggestion=None if config_ok else "Run `claude` once to initialize",
                repairable=True,
            )
        )

        # --- 4. Auth ---
        auth_ok = False
        if config_ok:
            try:
                cfg = json.loads(config_file.read_text())
                auth_ok = bool(cfg.get("apiKey") or cfg.get("oauthToken"))
            except (json.JSONDecodeError, OSError):
                pass
        results.append(
            CheckResult(
                checker_name="claude_auth",
                component="claude",
                severity=Severity.OK if auth_ok else Severity.WARNING,
                passed=auth_ok,
                message="API key or OAuth token configured" if auth_ok else "No API key or OAuth token found",
                suggestion=None if auth_ok else "Set ANTHROPIC_API_KEY or run `claude` login",
                repairable=False,
            )
        )

        # --- 5. Network ---
        net_ok = check_http_endpoint("https://api.anthropic.com")
        results.append(
            CheckResult(
                checker_name="claude_network",
                component="claude",
                severity=Severity.OK if net_ok else Severity.ERROR,
                passed=net_ok,
                message="API endpoint reachable" if net_ok else "Cannot reach api.anthropic.com",
                suggestion=None if net_ok else "Check your network or VPN connection",
                repairable=False,
            )
        )

        return results

    # -- lifecycle -------------------------------------------------------

    def install(self) -> Result:
        return Result.fail("Manual install required: npm install -g @anthropic-ai/claude-code")

    def uninstall(self) -> Result:
        return Result.fail("Manual uninstall: npm uninstall -g @anthropic-ai/claude-code")

    def update(self, version: str | None = None) -> UpdateResult:
        return UpdateResult(
            success=False,
            message="Update via npm: npm update -g @anthropic-ai/claude-code",
            to_version=version or "latest",
        )

    # -- runtime ---------------------------------------------------------

    def get_status(self) -> ProviderStatus:
        if find_executable(CLAUDE_CLI_NAME):
            return ProviderStatus.HEALTHY
        return ProviderStatus.NOT_INSTALLED

    def get_cli_path(self) -> Path | None:
        return find_executable(CLAUDE_CLI_NAME)

    def get_version(self) -> str | None:
        result = run([CLAUDE_CLI_NAME, "--version"], capture=True)
        return result.stdout.strip() if result.success else None
