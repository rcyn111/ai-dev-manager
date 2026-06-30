"""Rollback service."""

from __future__ import annotations

import logging

from aidev.core.objects import RollbackPoint

logger = logging.getLogger(__name__)


def list_rollback_points() -> list[RollbackPoint]:
    """Return all saved rollback points."""
    return []  # Placeholder


def rollback_to(point_id: str) -> None:
    logger.info("Rolling back to: %s", point_id)


def undo_last() -> None:
    logger.info("Undoing last operation.")
