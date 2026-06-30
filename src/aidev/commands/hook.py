"""aidev hook — manage hooks."""

import typer

app = typer.Typer(help="Manage hooks.")

@app.command("list")
def list_hooks_cmd() -> None:
    from aidev.services.hook import list_hooks
    for h in list_hooks():
        typer.echo(f"  {h.id} event={h.event} priority={h.priority} {'enabled' if h.enabled else 'disabled'}")

@app.command()
def add(event: str = typer.Argument(...), script: str = typer.Option(..., "--script", "-s", help="Script path.")) -> None:
    from aidev.services.hook import add_hook
    add_hook(event, script)

@app.command()
def remove(hook_id: str = typer.Argument(...)) -> None:
    from aidev.services.hook import remove_hook
    remove_hook(hook_id)

@app.command()
def enable(hook_id: str = typer.Argument(...)) -> None:
    from aidev.services.hook import enable_hook
    enable_hook(hook_id)

@app.command()
def disable(hook_id: str = typer.Argument(...)) -> None:
    from aidev.services.hook import disable_hook
    disable_hook(hook_id)

@app.command()
def run(event: str = typer.Argument(...)) -> None:
    from aidev.services.hook import run_hooks
    run_hooks(event)
