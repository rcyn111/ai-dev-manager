"""aidev backup — backup and restore environment state."""

import typer

app = typer.Typer(help="Backup and restore environment state.")

@app.command()
def create(
    full: bool = typer.Option(False, "--full", "-f", help="Full backup (configs + data)."),
    config_only: bool = typer.Option(False, "--config-only", "-c", help="Only config files."),
    output: str | None = typer.Option(None, "--output", "-o", help="Output directory."),
) -> None:
    """Create a timestamped backup of the current state."""
    from aidev.services.backup import create_backup

    backup = create_backup(full=full, config_only=config_only, output_dir=output)
    typer.echo(f"Backup created: {backup.id} ({backup.size_bytes} bytes)")

@app.command("list")
def list_backups() -> None:
    """List all backups."""
    from aidev.services.backup import list_backups as svc

    for b in svc():
        typer.echo(f"  {b.id}  {b.timestamp.isoformat()}  {b.type.value}  {b.size_bytes} bytes")

@app.command()
def restore(
    backup_id: str = typer.Argument(..., help="Backup ID to restore."),
    force: bool = typer.Option(False, "--force", "-f", help="Overwrite current state."),
) -> None:
    """Restore environment from a backup."""
    from aidev.services.backup import restore_backup

    restore_backup(backup_id, force=force)
    typer.echo(f"Restored from backup: {backup_id}")
