"""aidev skill — manage skills."""

import typer

app = typer.Typer(help="Manage skills.")

@app.command("list")
def list_skills_cmd() -> None:
    from aidev.services.skill import list_skills
    for s in list_skills():
        typer.echo(f"  {s['name']} ({s['provider']})")

@app.command()
def info(name: str = typer.Argument(...)) -> None:
    from aidev.services.skill import skill_info
    typer.echo(skill_info(name))

@app.command()
def install(name: str = typer.Argument(...)) -> None:
    from aidev.services.skill import install_skill
    install_skill(name)

@app.command()
def uninstall(name: str = typer.Argument(...)) -> None:
    from aidev.services.skill import uninstall_skill
    uninstall_skill(name)
