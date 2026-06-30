"""Hook script executor."""

from __future__ import annotations

import logging

from aidev.core.objects import Hook
from aidev.utils.shell import run

logger = logging.getLogger(__name__)


def execute_hook(hook: Hook) -> int:
    """Run a hook script. Returns the exit code."""
    logger.info("Executing hook: %s (event=%s)", hook.id, hook.event)
    result = run(
        [str(hook.script_path)],
        capture=True,
        timeout=hook.timeout_seconds,
    )
    if not result.success:
        logger.warning("Hook %s failed (rc=%d): %s", hook.id, result.returncode, result.stderr)
    return result.returncode
