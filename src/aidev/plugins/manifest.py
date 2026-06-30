"""Plugin manifest schema and helpers."""

from __future__ import annotations

from typing import Any

PLUGIN_MANIFEST_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "version": {"type": "string"},
        "min_framework": {"type": "string", "default": "1.0.0"},
        "dependencies": {"type": "array", "items": {"type": "string"}, "default": []},
        "plugin_type": {"type": "string", "default": "generic"},
        "description": {"type": "string"},
        "author": {"type": "string"},
    },
    "required": ["name", "version"],
}
