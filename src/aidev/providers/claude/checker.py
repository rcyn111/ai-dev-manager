"""Claude-specific health checkers — standalone Checker implementations."""

from __future__ import annotations

import json

from aidev.core.enums import Severity
from aidev.core.interfaces import Checker
from aidev.core.objects import CheckResult
from aidev.providers.claude.constants import CLAUDE_CLI_NAME, CLAUDE_CONFIG_DIR, CLAUDE_SETTINGS_FILE
from aidev.utils.shell import find_executable
from aidev.utils.system import get_home_dir


class ClaudeBinaryChecker(Checker):
    """Check if the claude CLI binary is installed and in PATH."""

    name = "claude_binary"

    def check(self) -> CheckResult:
        cli = find_executable(CLAUDE_CLI_NAME)
        if not cli:
            return CheckResult(
                checker_name=self.name,
                component="claude",
                severity=Severity.ERROR,
                passed=False,
                message=f"{CLAUDE_CLI_NAME} not found in PATH",
                suggestion="Run: npm install -g @anthropic-ai/claude-code",
                repairable=True,
            )
        return CheckResult(
            checker_name=self.name,
            component="claude",
            severity=Severity.OK,
            passed=True,
            message=f"Found: {cli}",
        )

    def can_repair(self, result: CheckResult) -> bool:
        return True


class ClaudeAuthChecker(Checker):
    """Check if Claude has valid authentication configured."""

    name = "claude_auth"

    def check(self) -> CheckResult:
        config_file = get_home_dir() / CLAUDE_CONFIG_DIR / CLAUDE_SETTINGS_FILE
        if not config_file.is_file():
            return CheckResult(
                checker_name=self.name,
                component="claude",
                severity=Severity.WARNING,
                passed=False,
                message=f"No settings file at {config_file}",
                suggestion="Run `claude` once to initialize",
                repairable=True,
            )
        try:
            cfg = json.loads(config_file.read_text())
            has_auth = bool(cfg.get("apiKey") or cfg.get("oauthToken"))
            if has_auth:
                return CheckResult(
                    checker_name=self.name,
                    component="claude",
                    severity=Severity.OK,
                    passed=True,
                    message="API key or OAuth token configured",
                )
            return CheckResult(
                checker_name=self.name,
                component="claude",
                severity=Severity.WARNING,
                passed=False,
                message="No API key or OAuth token found in settings.json",
                suggestion="Set ANTHROPIC_API_KEY or run `claude` login",
            )
        except (json.JSONDecodeError, OSError):
            return CheckResult(
                checker_name=self.name,
                component="claude",
                severity=Severity.ERROR,
                passed=False,
                message="Failed to parse settings.json",
                suggestion="Delete ~/.claude/settings.json and reinitialize",
                repairable=True,
            )
