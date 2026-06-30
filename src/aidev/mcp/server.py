"""MCP server process management."""

from __future__ import annotations

import logging
from pathlib import Path

from aidev.core.objects import MCPServer
from aidev.core.enums import MCPStatus
from aidev.utils.shell import run

logger = logging.getLogger(__name__)


def start_server(server: MCPServer) -> MCPServer:
    """Start an MCP server process. Updates server.pid and server.status."""
    # Placeholder — actual process management in v1 implementation
    logger.info("Starting MCP server: %s", server.name)
    server.status = MCPStatus.STARTING
    # In real impl: subprocess.Popen, capture pid
    server.status = MCPStatus.RUNNING
    server.pid = 0
    return server


def stop_server(server: MCPServer) -> MCPServer:
    """Stop an MCP server process."""
    logger.info("Stopping MCP server: %s", server.name)
    # In real impl: terminate process, wait
    server.status = MCPStatus.STOPPED
    server.pid = None
    return server


def restart_server(server: MCPServer) -> MCPServer:
    stop_server(server)
    return start_server(server)


def check_server_health(server: MCPServer) -> MCPStatus:
    """Check if an MCP server is alive by probing its port/pid."""
    if server.pid is None:
        return MCPStatus.STOPPED
    # In real impl: check if process is alive
    return MCPStatus.RUNNING
