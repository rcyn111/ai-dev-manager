"""aidev rollback — rollback to previous state."""

import typer

app = typer.Typer(help="Rollback to previous state.")

@app.command("list")
def list_points_cmd() -> None:
    """List available rollback points."""
    from aidev.services.rollback import list_rollback_points

    for rp in list_rollback_points():
        typer.echo(f"  {rp.id}  {rp.timestamp.isoformat()}  {rp.operation}")

@app.command("to")
def to_point(point: str = typer.Argument(..., help="Rollback point ID.")) -> None:
    """Rollback to a specific rollback point."""
    from aidev.services.rollback import rollback_to

    rollback_to(point)
    typer.echo(f"Rolled back to: {point}")

@app.command()
def undo() -> None:
    """Undo the last operation."""
    from aidev.services.rollback import undo_last

    undo_last()
    typer.echo("Last operation undone.")
