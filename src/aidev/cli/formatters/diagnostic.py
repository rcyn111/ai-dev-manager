"""Pretty-print a HealthReport for the 'doctor' command."""

from __future__ import annotations

from aidev.core.enums import Severity
from aidev.core.objects import HealthReport

_SEVERITY_ICONS = {
    Severity.OK: "✅",
    Severity.WARNING: "⚠️",
    Severity.ERROR: "❌",
    Severity.FATAL: "💀",
}


def print_diagnostic(report: HealthReport) -> None:
    icon = _SEVERITY_ICONS.get(report.overall, "❓")
    print(f"\n  {icon}  Health Report — {report.overall.name}")
    print(f"  {'─' * 40}")
    for c in report.checks:
        status_icon = "✓" if c.passed else "✗"
        sev_icon = _SEVERITY_ICONS.get(c.severity, "?")
        print(f"  {status_icon} {sev_icon} [{c.component}] {c.checker_name}: {c.message}")
        if c.suggestion:
            print(f"     💡 {c.suggestion}")
    print(f"\n  {report.summary}\n")
