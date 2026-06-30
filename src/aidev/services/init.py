"""Environment bootstrap service."""

from __future__ import annotations

import logging

from aidev.utils.system import get_config_dir, get_data_dir

logger = logging.getLogger(__name__)


def bootstrap(*, force: bool = False, from_path: str | None = None) -> None:
    """Create config directories, write default config, detect installed tools."""
    config_dir = get_config_dir()
    data_dir = get_data_dir()

    for d in [config_dir, data_dir]:
        if d.exists() and not force:
            logger.info("Directory already exists: %s (use --force to overwrite)", d)
        else:
            d.mkdir(parents=True, exist_ok=True)
            logger.info("Created: %s", d)

    logger.info("Environment bootstrapped at: %s", config_dir)
