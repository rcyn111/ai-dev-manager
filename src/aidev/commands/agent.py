"""aidev agent — manage agents."""

import typer

app = typer.Typer(help="Manage agents.")

@app.command("list")
def list_agents_cmd() -> None:
    from aidev.services.agent import list_agents
    for a in list_agents():
        typer.echo(f"  {a['name']} ({a['provider']})")

@app.command()
def info(name: str = typer.Argument(...)) -> None:
    from aidev.services.agent import agent_info
    import json
    typer.echo(json.dumps(agent_info(name), indent=2, default=str))

@app.command()
def config(name: str = typer.Argument(...)) -> None:
    from aidev.services.agent import agent_config
    typer.echo(agent_config(name))
