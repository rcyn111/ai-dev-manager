"""aidev provider — manage AI providers."""

import typer

app = typer.Typer(help="Manage AI providers.")

@app.command("list")
def list_providers() -> None:
    from aidev.services.provider import list_providers as svc
    for p in svc():
        status_icon = "✓" if p.enabled else "✗"
        typer.echo(f"  {status_icon} {p.name} v{p.version} [{p.status.value}]")

@app.command()
def add(name: str = typer.Argument(...), version: str | None = typer.Option(None, "--version", "-v")) -> None:
    from aidev.services.provider import add_provider
    result = add_provider(name, version)
    typer.echo(result.message)

@app.command()
def remove(name: str = typer.Argument(...)) -> None:
    from aidev.services.provider import remove_provider
    remove_provider(name)

@app.command()
def enable(name: str = typer.Argument(...)) -> None:
    from aidev.services.provider import enable_provider
    enable_provider(name)

@app.command()
def disable(name: str = typer.Argument(...)) -> None:
    from aidev.services.provider import disable_provider
    disable_provider(name)

@app.command()
def info(name: str = typer.Argument(...)) -> None:
    from aidev.services.provider import get_provider_info
    info = get_provider_info(name)
    typer.echo(f"Name: {info.name}")
    typer.echo(f"Version: {info.version}")
    typer.echo(f"Status: {info.status.value}")
    typer.echo(f"Enabled: {info.enabled}")

@app.command()
def config(name: str = typer.Argument(...)) -> None:
    """Show provider config schema."""
    from aidev.services.provider import get_provider_info
    import json
    info = get_provider_info(name)
    typer.echo(json.dumps(info.config_schema, indent=2))
