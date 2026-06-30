"""aidev mcp — manage MCP servers."""

import typer

app = typer.Typer(help="Manage MCP servers.")

@app.command("list")
def list_servers_cmd() -> None:
    from aidev.services.mcp import list_servers
    for s in list_servers():
        typer.echo(f"  {s.name} [{s.status.value}] {s.command} {' '.join(s.args)}")

@app.command()
def add(name: str = typer.Argument(...), command: str = typer.Argument(...), template: str | None = typer.Option(None, "--from", help="From template.")) -> None:
    from aidev.services.mcp import add_server
    add_server(name, command, template)

@app.command()
def remove(name: str = typer.Argument(...)) -> None:
    from aidev.services.mcp import remove_server
    remove_server(name)

@app.command("start")
def start_cmd(name: str = typer.Argument(...)) -> None:
    from aidev.services.mcp import start_server_cmd
    start_server_cmd(name)

@app.command("stop")
def stop_cmd(name: str = typer.Argument(...)) -> None:
    from aidev.services.mcp import stop_server_cmd
    stop_server_cmd(name)

@app.command("restart")
def restart_cmd(name: str = typer.Argument(...)) -> None:
    from aidev.services.mcp import restart_server_cmd
    restart_server_cmd(name)

@app.command()
def logs(name: str = typer.Argument(...)) -> None:
    from aidev.services.mcp import server_logs
    for line in server_logs(name):
        typer.echo(line)

@app.command("templates")
def list_templates_cmd() -> None:
    from aidev.services.mcp import list_templates
    for t in list_templates():
        typer.echo(f"  {t}")
