"""Auto-discover Checker and Repairer implementations from provider modules."""

from __future__ import annotations

import importlib
import logging

from aidev.core.interfaces import Checker, Repairer

logger = logging.getLogger(__name__)


def _find_subclasses(module_path: str, base_class: type) -> list:
    """Import a module and find all concrete subclasses of base_class."""
    try:
        mod = importlib.import_module(module_path)
    except ImportError:
        logger.debug("Module not found: %s", module_path)
        return []
    except Exception:
        logger.exception("Failed to import module: %s", module_path)
        return []

    found = []
    for attr_name in dir(mod):
        obj = getattr(mod, attr_name)
        try:
            if isinstance(obj, type) and issubclass(obj, base_class) and obj is not base_class:
                found.append(obj())
        except TypeError:
            continue
    return found


def discover_checkers() -> list[Checker]:
    """Discover all Checker implementations across all provider packages."""
    from aidev.providers import _CHECKER_MODULES

    all_checkers: list[Checker] = []
    for provider_name, module_path in _CHECKER_MODULES.items():
        checkers = _find_subclasses(module_path, Checker)
        if checkers:
            logger.info("Loaded %d checker(s) for %s", len(checkers), provider_name)
        all_checkers.extend(checkers)
    return all_checkers


def discover_repairers() -> list[Repairer]:
    """Discover all Repairer implementations across all provider packages."""
    from aidev.providers import _REPAIRER_MODULES

    all_repairers: list[Repairer] = []
    for provider_name, module_path in _REPAIRER_MODULES.items():
        repairers = _find_subclasses(module_path, Repairer)
        if repairers:
            logger.info("Loaded %d repairer(s) for %s", len(repairers), provider_name)
        all_repairers.extend(repairers)
    return all_repairers
