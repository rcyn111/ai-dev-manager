"""MCP server manifest schema (mcp.json format)."""

from __future__ import annotations

from typing import Any

MCP_MANIFEST_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "mcpServers": {
            "type": "object",
            "additionalProperties": {
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "args": {"type": "array", "items": {"type": "string"}, "default": []},
                    "env": {"type": "object", "additionalProperties": {"type": "string"}, "default": {}},
                },
                "required": ["command"],
            },
        }
    },
}
