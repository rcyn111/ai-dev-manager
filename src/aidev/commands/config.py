"""aidev config — manage aidev configuration."""

import typer

app = typer.Typer(help="Manage aidev configuration.")

@app.command()
def show(effective: bool = typer.Option(False, "--effective", "-e", help="Show merged config.")) -> None:
    from aidev.services.config import show_config
    import json
    cfg = show_config(effective=effective)
    typer.echo(json.dumps(cfg, indent=2, default=str))

@app.command()
def get(key: str = typer.Argument(...)) -> None:
    from aidev.services.config import get_config
    typer.echo(get_config(key))

@app.command("set")
def set_value(key: str = typer.Argument(...), value: str = typer.Argument(...)) -> None:
    from aidev.services.config import set_config
    set_config(key, value)

@app.command()
def unset(key: str = typer.Argument(...)) -> None:
    from aidev.services.config import unset_config
    unset_config(key)

@app.command()
def edit() -> None:
    from aidev.services.config import edit_config
    edit_config()

@app.command()
def validate() -> None:
    from aidev.services.config import validate_config
    errors = validate_config()
    if errors:
        for e in errors:
            typer.echo(f"  ERROR: {e}", err=True)
        raise typer.Exit(1)
    typer.echo("Config is valid.")
