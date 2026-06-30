"""aidev plugin — manage plugins."""

import typer

app = typer.Typer(help="Manage plugins.")

@app.command("list")
def list_plugins_cmd() -> None:
    from aidev.services.plugin import list_plugins
    for p in list_plugins():
        typer.echo(f"  {p.name} v{p.version} [{p.plugin_type}] {'enabled' if p.enabled else 'disabled'}")

@app.command()
def install(name: str = typer.Argument(...), path: str | None = typer.Option(None, "--path", help="Install from local path.")) -> None:
    from aidev.services.plugin import install_plugin
    install_plugin(name, path)

@app.command()
def uninstall(name: str = typer.Argument(...)) -> None:
    from aidev.services.plugin import uninstall_plugin
    uninstall_plugin(name)

@app.command()
def enable(name: str = typer.Argument(...)) -> None:
    from aidev.services.plugin import enable_plugin
    enable_plugin(name)

@app.command()
def disable(name: str = typer.Argument(...)) -> None:
    from aidev.services.plugin import disable_plugin
    disable_plugin(name)

@app.command()
def search(query: str = typer.Argument(...)) -> None:
    from aidev.services.plugin import search_plugins
    for p in search_plugins(query):
        typer.echo(f"  {p}")
