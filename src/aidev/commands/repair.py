"""aidev repair — auto-repair broken configurations."""

import typer

app = typer.Typer(help="Auto-repair broken configurations.", invoke_without_command=True)


@app.callback()
def repair(
    dry_run: bool = typer.Option(False, "--dry-run", help="Show what would be fixed."),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="Confirm each fix."),
    fix_all: bool = typer.Option(False, "--all", "-a", help="Repair everything possible."),
) -> None:
    """Run health checks, then attempt to repair all repairable issues."""
    from aidev.services.doctor import run_doctor
    from aidev.services.repair import run_repair

    report = run_doctor()
    result = run_repair(report, dry_run=dry_run, interactive=interactive, fix_all=fix_all)
    if not result.success:
        typer.echo(f"Repair failed: {result.message}", err=True)
        raise typer.Exit(1)
    typer.echo("Repair complete.")
