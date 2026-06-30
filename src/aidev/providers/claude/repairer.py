"""Claude-specific repair strategies."""

from __future__ import annotations

import logging

from aidev.core.interfaces import Repairer
from aidev.core.objects import CheckResult
from aidev.core.results import RepairResult
from aidev.providers.claude.constants import CLAUDE_CLI_NAME, CLAUDE_CONFIG_DIR, CLAUDE_SETTINGS_FILE
from aidev.utils.shell import run
from aidev.utils.system import get_home_dir

logger = logging.getLogger(__name__)


class ClaudeInstallRepairer(Repairer):
    """Repair missing Claude Code binary by installing via npm."""

    name = "claude_binary"

    def repair(self, result: CheckResult) -> RepairResult:
        logger.info("Installing Claude Code via npm...")
        outcome = run(["npm", "install", "-g", "@anthropic-ai/claude-code"], capture=True, timeout=120)
        if outcome.success:
            return RepairResult(checker_name=self.name, success=True, message="Claude Code installed successfully.")
        return RepairResult(checker_name=self.name, success=False, message=f"npm install failed: {outcome.stderr[:200]}")

    def dry_run(self, result: CheckResult) -> list[str]:
        return ["npm install -g @anthropic-ai/claude-code"]


class ClaudeConfigRepairer(Repairer):
    """Repair missing Claude config by creating ~/.claude/settings.json."""

    name = "claude_config"

    def repair(self, result: CheckResult) -> RepairResult:
        config_dir = get_home_dir() / CLAUDE_CONFIG_DIR
        settings_file = config_dir / CLAUDE_SETTINGS_FILE
        try:
            config_dir.mkdir(parents=True, exist_ok=True)
            if not settings_file.exists():
                settings_file.write_text("{}\n")
            return RepairResult(checker_name=self.name, success=True, message=f"Created {settings_file}")
        except OSError as exc:
            return RepairResult(checker_name=self.name, success=False, message=str(exc))

    def dry_run(self, result: CheckResult) -> list[str]:
        config_dir = get_home_dir() / CLAUDE_CONFIG_DIR
        settings_file = config_dir / CLAUDE_SETTINGS_FILE
        return [f"mkdir -p {config_dir}", f"Create {settings_file}"]
