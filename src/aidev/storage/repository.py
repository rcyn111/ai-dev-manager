"""Repository implementations — JSON file and SQLite backends."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any, Generic, TypeVar

from aidev.core.interfaces import Repository

T = TypeVar("T")
logger = logging.getLogger(__name__)


class JsonFileRepository(Repository[T], Generic[T]):
    """Stores entities as a JSON array on disk. Good for v1."""

    def __init__(self, file_path: Path, factory: Callable[..., T], key_field: str = "id"):
        self._path = file_path
        self._factory = factory
        self._key = key_field

    def _read(self) -> list[dict]:
        if not self._path.exists():
            return []
        return json.loads(self._path.read_text())

    def _write(self, items: list[dict]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(items, indent=2, default=str))

    def get(self, id: str) -> T | None:
        for item in self._read():
            if item.get(self._key) == id:
                return self._factory(**item)
        return None

    def list(self, **filters: Any) -> list[T]:
        items = self._read()
        for k, v in filters.items():
            items = [i for i in items if i.get(k) == v]
        return [self._factory(**i) for i in items]

    def save(self, entity: T) -> None:
        items = self._read()
        key_value = getattr(entity, self._key)
        for i, item in enumerate(items):
            if item.get(self._key) == key_value:
                items[i] = _entity_to_dict(entity)
                break
        else:
            items.append(_entity_to_dict(entity))
        self._write(items)

    def delete(self, id: str) -> None:
        items = self._read()
        items = [i for i in items if i.get(self._key) != id]
        self._write(items)

    def exists(self, id: str) -> bool:
        return self.get(id) is not None


def _entity_to_dict(entity: Any) -> dict:
    """Convert a dataclass instance to a dict, handling Path and enums."""
    import dataclasses
    from enum import Enum
    from pathlib import Path as _Path

    result = {}
    for f in dataclasses.fields(entity):
        val = getattr(entity, f.name)
        if isinstance(val, _Path):
            val = str(val)
        elif isinstance(val, Enum):
            val = val.value
        elif isinstance(val, (set, frozenset)):
            val = [v.value if isinstance(v, Enum) else v for v in val]
        result[f.name] = val
    return result
