"""Health check orchestration service."""

from __future__ import annotations

import logging

from aidev.core.enums import Severity
from aidev.core.objects import CheckResult, HealthReport
from aidev.core.registry import get_provider_registry, get_platform_registry

logger = logging.getLogger(__name__)


def run_doctor(*, provider: str | None = None, platform: str | None = None) -> HealthReport:
    """Run health checks across all (or specified) providers and platforms."""
    results: list[CheckResult] = []

    if provider:
        p = get_provider_registry().get(provider)
        results.extend(p.check_health())
    elif platform:
        pf = get_platform_registry().get(platform)
        results.extend(pf.check_health())
    else:
        for p in get_provider_registry().list_all():
            try:
                results.extend(p.check_health())
            except Exception:
                logger.exception("Health check failed for provider: %s", p.name)
        for pf in get_platform_registry().list_all():
            try:
                results.extend(pf.check_health())
            except Exception:
                logger.exception("Health check failed for platform: %s", pf.name)

    # Determine overall severity
    severities = [r.severity for r in results] if results else [Severity.OK]
    overall = max(severities, key=lambda s: s.value)

    return HealthReport(overall=overall, checks=results, summary=f"{sum(1 for r in results if r.passed)}/{len(results)} checks passed")
