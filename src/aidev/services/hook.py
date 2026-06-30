"""Hook lifecycle service."""

from __future__ import annotations

import logging
import uuid
from pathlib import Path

from aidev.core.objects import Hook

logger = logging.getLogger(__name__)

_hooks: list[Hook] = []


def list_hooks() -> list[Hook]:
    return _hooks


def add_hook(event: str, script: str) -> None:
    hook = Hook(id=uuid.uuid4().hex[:12], event=event, script_path=Path(script))
    _hooks.append(hook)
    logger.info("Hook added: %s on %s", hook.id, event)


def remove_hook(hook_id: str) -> None:
    global _hooks
    _hooks = [h for h in _hooks if h.id != hook_id]


def enable_hook(hook_id: str) -> None:
    for h in _hooks:
        if h.id == hook_id:
            h.enabled = True


def disable_hook(hook_id: str) -> None:
    for h in _hooks:
        if h.id == hook_id:
            h.enabled = False


def run_hooks(event: str) -> None:
    for h in _hooks:
        if h.event == event and h.enabled:
            logger.info("Running hook: %s", h.id)
