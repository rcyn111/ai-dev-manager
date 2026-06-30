"""aidev update — update components."""

import typer

app = typer.Typer(help="Update components.")

@app.command()
def check() -> None:
    """Check for available updates."""
    from aidev.services.update import check_updates
    updates = check_updates()
    if not updates:
        typer.echo("Everything is up to date.")
    for u in updates:
        typer.echo(f"  {u['name']}: {u['current']} → {u['latest']}")

@app.command("self")
def self_update(version: str | None = typer.Option(None, "--version", "-v", help="Specific version.")) -> None:
    """Update aidev itself."""
    from aidev.services.update import update_self
    update_self(version)

@app.command("provider")
def provider_update(name: str = typer.Argument(...), all_providers: bool = typer.Option(False, "--all", help="All providers.")) -> None:
    """Update a provider."""
    from aidev.services.update import update_provider
    update_provider(name, all_providers)
