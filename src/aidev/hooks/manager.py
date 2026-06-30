"""Hook lifecycle manager."""

from __future__ import annotations

import logging
from pathlib import Path

from aidev.core.events import EventType, get_event_bus
from aidev.core.objects import Hook
from aidev.hooks.executor import execute_hook

logger = logging.getLogger(__name__)

# Built-in event → hook mapping
BUILTIN_HOOK_EVENTS = [
    EventType.PRE_CHECK,
    EventType.POST_CHECK,
    EventType.PRE_REPAIR,
    EventType.POST_REPAIR,
    EventType.PRE_UPDATE,
    EventType.POST_UPDATE,
    EventType.PRE_BACKUP,
    EventType.POST_BACKUP,
    EventType.PRE_RESTORE,
    EventType.POST_RESTORE,
    EventType.PRE_ROLLBACK,
    EventType.POST_ROLLBACK,
    EventType.ON_ERROR,
    EventType.PROVIDER_ADDED,
    EventType.PROVIDER_REMOVED,
    EventType.PLUGIN_LOADED,
]


def register_hook(hook: Hook) -> None:
    """Register a hook with the event bus so it fires on its event."""
    bus = get_event_bus()

    def handler(event):
        if hook.enabled:
            execute_hook(hook)

    bus.subscribe(hook.event, handler)
    logger.info("Hook registered: %s on %s (priority=%d)", hook.id, hook.event, hook.priority)


def load_hooks(hooks: list[Hook]) -> None:
    """Register a list of hooks."""
    for hook in hooks:
        if hook.enabled:
            register_hook(hook)
