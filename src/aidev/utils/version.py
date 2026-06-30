"""Semantic version utilities."""

from __future__ import annotations

import re

_VERSION_RE = re.compile(r"^(\d+)\.(\d+)(?:\.(\d+))?(?:[.-]?(.+))?$")


def parse_version(version: str) -> tuple[int, int, int, str | None]:
    """Parse a semver string into (major, minor, patch, pre_release).

    Accepts both three-part (1.2.3) and two-part (0.10 → 0.10.0) versions.
    """
    v = version.strip().lstrip("v")
    m = _VERSION_RE.match(v)
    if not m:
        raise ValueError(f"Invalid version string: {version!r}")
    return int(m[1]), int(m[2]), int(m[3] or "0"), m[4] or None


def compare_versions(a: str, b: str) -> int:
    """Compare two semver strings. Returns -1, 0, or 1."""
    ma, mi_a, p_a, pr_a = parse_version(a)
    mb, mi_b, p_b, pr_b = parse_version(b)
    if (ma, mi_a, p_a) < (mb, mi_b, p_b):
        return -1
    if (ma, mi_a, p_a) > (mb, mi_b, p_b):
        return 1
    # pre-release: no pre > any pre
    if pr_a is None and pr_b is None:
        return 0
    if pr_a is None:
        return 1
    if pr_b is None:
        return -1
    return (pr_a > pr_b) - (pr_a < pr_b)


def is_compatible(plugin_min_framework: str, core_version: str) -> bool:
    """Check if the plugin's min_framework requirement is satisfied."""
    return compare_versions(core_version, plugin_min_framework) >= 0
