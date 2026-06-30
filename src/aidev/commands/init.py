"""aidev init — bootstrap a new AI dev environment."""

import typer

app = typer.Typer(help="Bootstrap a new AI dev environment.", invoke_without_command=True)


@app.callback()
def init(
    force: bool = typer.Option(False, "--force", "-f", help="Overwrite existing config."),
    from_path: str | None = typer.Option(None, "--from", help="Initialize from existing config path."),
) -> None:
    """Create config directories, write defaults, detect existing tools."""
    from aidev.services.init import bootstrap

    bootstrap(force=force, from_path=from_path)
