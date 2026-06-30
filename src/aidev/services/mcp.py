"""MCP server lifecycle service."""

from __future__ import annotations

import logging

from aidev.core.objects import MCPServer
from aidev.mcp.registry import load_servers, save_servers
from aidev.mcp.server import check_server_health, start_server, stop_server, restart_server

logger = logging.getLogger(__name__)


def list_servers() -> list[MCPServer]:
    return load_servers()


def add_server(name: str, command: str, template: str | None = None) -> None:
    servers = load_servers()
    servers.append(MCPServer(name=name, command=command))
    save_servers(servers)


def remove_server(name: str) -> None:
    servers = [s for s in load_servers() if s.name != name]
    save_servers(servers)


def start_server_cmd(name: str) -> None:
    for s in load_servers():
        if s.name == name:
            start_server(s)
            save_servers(load_servers())
            return


def stop_server_cmd(name: str) -> None:
    for s in load_servers():
        if s.name == name:
            stop_server(s)
            save_servers(load_servers())
            return


def restart_server_cmd(name: str) -> None:
    for s in load_servers():
        if s.name == name:
            restart_server(s)
            save_servers(load_servers())
            return


def server_logs(name: str) -> list[str]:
    return [f"No logs available for {name}"]


def list_templates() -> list[str]:
    return ["filesystem", "github", "postgres"]
