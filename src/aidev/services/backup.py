"""Backup and restore service."""

from __future__ import annotations

import hashlib
import json
import logging
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

from aidev.core.enums import BackupType
from aidev.core.objects import Backup
from aidev.utils.system import get_config_dir, get_data_dir

logger = logging.getLogger(__name__)

# Store backups OUTSIDE the config/data tree so restore doesn't delete them.
BACKUP_DIR = Path.home() / ".aidev_backups"
MAX_BACKUPS = 10


# -- public API ---------------------------------------------------------


def create_backup(*, full: bool = False, config_only: bool = False, output_dir: str | None = None) -> Backup:
    """Create a timestamped backup of the current state."""
    backup_id = uuid.uuid4().hex[:12]
    backup_type = BackupType.FULL if full else BackupType.CONFIG_ONLY
    dest = Path(output_dir) if output_dir else BACKUP_DIR
    dest.mkdir(parents=True, exist_ok=True)

    archive = dest / f"backup-{backup_id}"
    archive.mkdir()

    config_dir = get_config_dir()
    if config_dir.exists() and any(config_dir.iterdir()):
        _copytree_ignore(config_dir, archive / "config", ignore_dirs={BACKUP_DIR})
    else:
        (archive / "config").mkdir(parents=True, exist_ok=True)

    if not config_only:
        data_dir = get_data_dir()
        if data_dir.exists() and any(data_dir.iterdir()):
            _copytree_ignore(data_dir, archive / "data", ignore_dirs={BACKUP_DIR})
        else:
            (archive / "data").mkdir(parents=True, exist_ok=True)

    total = sum(f.stat().st_size for f in archive.rglob("*") if f.is_file())
    checksum = _compute_checksum(archive)

    backup = Backup(
        id=backup_id,
        timestamp=datetime.now(timezone.utc),
        type=backup_type,
        path=archive,
        size_bytes=total,
        checksum=checksum,
    )
    _save_backup_index(backup)
    _rotate_backups()
    logger.info("Backup created: %s (%d bytes, %d files)", backup.id, backup.size_bytes, _count_files(archive))
    return backup


def list_backups() -> list[Backup]:
    """List all backups from the index."""
    return _load_backup_index()


def restore_backup(backup_id: str, *, force: bool = False) -> Backup:
    """Restore environment state from a backup."""
    backups = _load_backup_index()
    match = next((b for b in backups if b.id == backup_id), None)
    if not match:
        raise FileNotFoundError(f"Backup not found: {backup_id}")

    backup_path = match.path
    if not backup_path.exists():
        raise FileNotFoundError(f"Backup archive missing on disk: {backup_path}")

    config_dir = get_config_dir()
    data_dir = get_data_dir()

    if not force and (config_dir.exists() or data_dir.exists()):
        raise RuntimeError("Target directories exist. Use --force to overwrite current state.")

    restored_count = 0

    config_backup = backup_path / "config"
    if config_backup.exists():
        if config_dir.exists():
            shutil.rmtree(config_dir)
        shutil.copytree(config_backup, config_dir)
        restored_count += _count_files(config_backup)
        logger.info("Config restored: %d files", restored_count)
    else:
        # Backup might be config-only with empty config dir
        config_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Config dir recreated (backup had no config files)")

    data_backup = backup_path / "data"
    if data_backup.exists():
        if data_dir.exists():
            shutil.rmtree(data_dir)
        shutil.copytree(data_backup, data_dir)
        dc = _count_files(data_backup)
        restored_count += dc
        logger.info("Data restored: %d files", dc)

    logger.info("Restore complete from backup %s: %d files restored", backup_id, restored_count)
    return match


# -- internal -----------------------------------------------------------


def _backup_index_path() -> Path:
    return BACKUP_DIR / "index.json"


def _load_backup_index() -> list[Backup]:
    path = _backup_index_path()
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text())
        return [
            Backup(
                id=r["id"],
                timestamp=datetime.fromisoformat(r["timestamp"]),
                type=BackupType(r["type"]),
                path=Path(r["path"]),
                size_bytes=r.get("size_bytes", 0),
                checksum=r.get("checksum", ""),
                metadata=r.get("metadata", {}),
            )
            for r in raw
        ]
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        logger.error("Corrupt backup index: %s", exc)
        return []


def _save_backup_index(backup: Backup) -> None:
    index = _load_backup_index()
    index.append(backup)
    _write_backup_index(index)


def _write_backup_index(index: list[Backup]) -> None:
    _backup_index_path().parent.mkdir(parents=True, exist_ok=True)
    entries = [
        {
            "id": b.id,
            "timestamp": b.timestamp.isoformat(),
            "type": b.type.value,
            "path": str(b.path),
            "size_bytes": b.size_bytes,
            "checksum": b.checksum,
            "metadata": b.metadata,
        }
        for b in index
    ]
    _backup_index_path().write_text(json.dumps(entries, indent=2))


def _rotate_backups() -> None:
    """Remove oldest backups if count exceeds MAX_BACKUPS."""
    index = _load_backup_index()
    if len(index) <= MAX_BACKUPS:
        return
    to_remove = sorted(index, key=lambda b: b.timestamp)[: len(index) - MAX_BACKUPS]
    for old in to_remove:
        if old.path.exists():
            shutil.rmtree(old.path)
            logger.info("Rotated out old backup: %s", old.id)
        index.remove(old)
    _write_backup_index(index)


def _compute_checksum(archive: Path) -> str:
    """Compute SHA-256 checksum over all files in the archive."""
    sha = hashlib.sha256()
    for f in sorted(archive.rglob("*")):
        if f.is_file():
            sha.update(f.read_bytes())
    return sha.hexdigest()


def _count_files(directory: Path) -> int:
    return sum(1 for _ in directory.rglob("*") if _.is_file())


def _copytree_ignore(src: Path, dst: Path, *, ignore_dirs: set[Path] | None = None) -> None:
    """shutil.copytree with ignore support for specific directories."""

    def _ignore(path: str, names: list[str]) -> set[str]:
        ignored: set[str] = set()
        for name in names:
            full = Path(path) / name
            if ignore_dirs and full in ignore_dirs:
                ignored.add(name)
        return ignored

    shutil.copytree(src, dst, dirs_exist_ok=True, ignore=_ignore if ignore_dirs else None)
