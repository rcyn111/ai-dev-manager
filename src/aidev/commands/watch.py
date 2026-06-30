"""aidev watch — manage watch bridges."""

import typer

app = typer.Typer(help="Manage watch bridges.")

@app.command()
def status() -> None:
    from aidev.services.watch import watch_status
    s = watch_status()
    typer.echo(f"Connected: {s['connected']}, Paired: {s['paired']}")

@app.command()
def pair() -> None:
    from aidev.services.watch import pair_watch
    pair_watch()

@app.command()
def unpair() -> None:
    from aidev.services.watch import unpair_watch
    unpair_watch()

@app.command()
def install() -> None:
    from aidev.services.watch import install_companion
    install_companion()

@app.command()
def logs() -> None:
    from aidev.services.watch import watch_logs
    for line in watch_logs():
        typer.echo(line)
