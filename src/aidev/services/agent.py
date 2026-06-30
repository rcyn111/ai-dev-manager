"""Agent management service."""

from __future__ import annotations


def list_agents() -> list[dict]:
    return []


def agent_info(name: str) -> dict:
    return {"name": name, "provider": "unknown"}


def agent_config(name: str) -> str:
    return f"No config for agent: {name}"
