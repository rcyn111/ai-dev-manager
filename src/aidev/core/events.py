"""Event types and EventBus implementation."""

from __future__ import annotations

import logging
from collections import defaultdict
from collections.abc import Callable
from datetime import datetime, timezone
from typing import Any

from aidev.core.objects import Event

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Known event type strings
# ---------------------------------------------------------------------------


class EventType:
    PROVIDER_ADDED = "provider.added"
    PROVIDER_REMOVED = "provider.removed"
    PROVIDER_ENABLED = "provider.enabled"
    PROVIDER_DISABLED = "provider.disabled"
    PROVIDER_UPDATED = "provider.updated"

    PLATFORM_CONNECTED = "platform.connected"
    PLATFORM_DISCONNECTED = "platform.disconnected"

    PLUGIN_LOADED = "plugin.loaded"
    PLUGIN_ENABLED = "plugin.enabled"
    PLUGIN_DISABLED = "plugin.disabled"

    PRE_CHECK = "pre_check"
    POST_CHECK = "post_check"
    PRE_REPAIR = "pre_repair"
    POST_REPAIR = "post_repair"
    PRE_UPDATE = "pre_update"
    POST_UPDATE = "post_update"
    PRE_BACKUP = "pre_backup"
    POST_BACKUP = "post_backup"
    PRE_RESTORE = "pre_restore"
    POST_RESTORE = "post_restore"
    PRE_ROLLBACK = "pre_rollback"
    POST_ROLLBACK = "post_rollback"

    ON_ERROR = "on_error"


Handler = Callable[[Event], None]


class EventBus:
    """In-process pub/sub for decoupling cross-cutting concerns.

    Handlers that raise exceptions are caught and logged; the bus never
    fails the caller. Handlers run synchronously in publish order to keep
    the API simple for v1. A future version may add async / isolated modes.
    """

    def __init__(self) -> None:
        self._handlers: dict[str, list[Handler]] = defaultdict(list)

    def subscribe(self, event_type: str, handler: Handler) -> None:
        self._handlers[event_type].append(handler)

    def unsubscribe(self, event_type: str, handler: Handler) -> None:
        try:
            self._handlers[event_type].remove(handler)
        except ValueError:
            pass

    def publish(self, event_type: str, /, payload: dict[str, Any] | None = None, *, source: str = "") -> None:
        event = Event(type=event_type, payload=payload or {}, timestamp=datetime.now(timezone.utc), source=source)
        for handler in self._handlers.get(event_type, []):
            try:
                handler(event)
            except Exception:
                logger.exception("EventBus handler for %s raised an exception", event_type)

    def clear(self) -> None:
        self._handlers.clear()


# ---------------------------------------------------------------------------
# Singleton
# ---------------------------------------------------------------------------

_bus: EventBus | None = None


def get_event_bus() -> EventBus:
    global _bus
    if _bus is None:
        _bus = EventBus()
    return _bus
