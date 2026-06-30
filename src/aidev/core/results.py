"""Result types used throughout the system."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Result:
    """General-purpose operation result."""

    success: bool
    message: str = ""
    data: Any = None

    @staticmethod
    def ok(message: str = "", data: Any = None) -> Result:
        return Result(success=True, message=message, data=data)

    @staticmethod
    def fail(message: str = "", data: Any = None) -> Result:
        return Result(success=False, message=message, data=data)


@dataclass
class UpdateResult(Result):
    """Result of an update operation."""

    from_version: str | None = None
    to_version: str = ""
    backup_id: str | None = None


@dataclass
class ValidationError:
    """A single config validation failure."""

    field: str = ""
    message: str = ""
    code: str = ""


@dataclass
class RepairResult:
    """Outcome of a repair attempt."""

    checker_name: str
    success: bool
    message: str
