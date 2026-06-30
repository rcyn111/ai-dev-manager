"""Skill management service."""

from __future__ import annotations


def list_skills() -> list[dict]:
    return []


def skill_info(name: str) -> str:
    return f"Skill: {name}"


def install_skill(name: str) -> None:
    pass


def uninstall_skill(name: str) -> None:
    pass
