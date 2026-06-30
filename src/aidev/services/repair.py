"""Auto-repair orchestration service."""

from __future__ import annotations

import logging
import sys
from datetime import datetime, timezone

import typer

from aidev.core.objects import HealthReport, RollbackPoint
from aidev.core.results import RepairResult, Result

logger = logging.getLogger(__name__)


def run_repair(report: HealthReport, *, dry_run: bool = False, interactive: bool = False, fix_all: bool = False) -> Result:
    """Attempt to repair all repairable issues in a HealthReport."""
    repairable = [r for r in report.checks if r.repairable and not r.passed]

    if not repairable:
        return Result.ok("Nothing to repair.")

    from aidev.core.registry import get_repairer_registry

    registry = get_repairer_registry()
    repairer_map: dict[str, object] = {}
    for r in registry.list_all():
        repairer_map[r.name] = r

    if dry_run:
        steps: list[str] = []
        for check in repairable:
            repairer = repairer_map.get(check.checker_name)
            if repairer:
                try:
                    steps.extend(repairer.dry_run(check))
                except Exception as exc:
                    steps.append(f"[ERROR] {check.checker_name}: {exc}")
            else:
                steps.append(check.suggestion or f"Manual fix: {check.message}")
        for step in steps:
            typer.echo(f"  [DRY RUN] {step}")
        return Result.ok(f"Dry run: {len(repairable)} item(s) would be fixed, {len(steps)} step(s).")

    if not fix_all and not interactive:
        return Result.fail("Use --all to auto-repair all issues, or --interactive to confirm each fix.")

    # Auto-backup before any mutation
    from aidev.services.backup import create_backup

    backup = create_backup(full=False, config_only=True)
    rollback = RollbackPoint(
        operation="pre-repair-auto-backup",
        snapshot=backup,
        timestamp=datetime.now(timezone.utc),
    )
    logger.info("Rollback point created: %s (backup %s)", rollback.id, backup.id)

    # Execute repairs
    fixed = 0
    failed = 0
    for check in repairable:
        repairer = repairer_map.get(check.checker_name)
        if not repairer:
            logger.warning("No repairer registered for check: %s — skipping.", check.checker_name)
            if interactive:
                typer.echo(f"  ⏭ Skipping: {check.checker_name} (no repairer available)")
            continue

        if interactive:
            typer.echo(f"\n  Fix: {check.checker_name}")
            typer.echo(f"  Issue: {check.message}")
            if check.suggestion:
                typer.echo(f"  Suggestion: {check.suggestion}")
            answer = typer.prompt("  Apply this fix?", default="n", show_default=True).strip().lower()
            if answer not in ("y", "yes"):
                typer.echo("  ⏭ Skipped.")
                continue

        try:
            outcome = repairer.repair(check)
        except Exception as exc:
            logger.exception("Repairer %s crashed", check.checker_name)
            outcome = RepairResult(checker_name=check.checker_name, success=False, message=str(exc))

        if outcome.success:
            fixed += 1
            logger.info("Repaired: %s — %s", check.checker_name, outcome.message)
            if interactive or fix_all:
                typer.echo(f"  ✅ {check.checker_name}: {outcome.message}")
        else:
            failed += 1
            logger.error("Repair failed for %s: %s", check.checker_name, outcome.message)
            if interactive or fix_all:
                typer.echo(f"  ❌ {check.checker_name}: {outcome.message}")

    return Result.ok(f"Repaired {fixed}/{len(repairable)} issue(s){' (' + str(failed) + ' failed)' if failed else ''}.")
