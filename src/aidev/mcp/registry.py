"""MCP server discovery and registry."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from aidev.core.objects import MCPServer
from aidev.utils.system import get_config_dir

logger = logging.getLogger(__name__)


def get_mcp_config_path() -> Path:
    return get_config_dir() / "mcp_servers.json"


def load_servers() -> list[MCPServer]:
    """Load all configured MCP servers from disk."""
    path = get_mcp_config_path()
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text())
        return [_dict_to_server(d) for d in data.get("servers", [])]
    except (json.JSONDecodeError, KeyError) as exc:
        logger.error("Failed to load MCP config: %s", exc)
        return []


def save_servers(servers: list[MCPServer]) -> None:
    """Persist MCP server list to disk."""
    path = get_mcp_config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"servers": [_server_to_dict(s) for s in servers]}
    path.write_text(json.dumps(data, indent=2, default=str))


def _dict_to_server(d: dict) -> MCPServer:
    return MCPServer(
        name=d["name"],
        command=d["command"],
        args=d.get("args", []),
        env=d.get("env", {}),
        port=d.get("port"),
        auto_start=d.get("auto_start", False),
    )


def _server_to_dict(s: MCPServer) -> dict:
    return {
        "name": s.name,
        "command": s.command,
        "args": s.args,
        "env": s.env,
        "port": s.port,
        "auto_start": s.auto_start,
    }
