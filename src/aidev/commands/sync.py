"""aidev sync — cross-device sync."""

import typer

app = typer.Typer(help="Cross-device sync.")

@app.command()
def push() -> None:
    from aidev.services.sync import push_config
    push_config()
    typer.echo("Config pushed.")

@app.command()
def pull() -> None:
    from aidev.services.sync import pull_config
    pull_config()
    typer.echo("Config pulled.")

@app.command()
def status() -> None:
    from aidev.services.sync import sync_status
    typer.echo(sync_status())
