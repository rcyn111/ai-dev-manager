"""aidev status — show current environment state."""

import typer

app = typer.Typer(help="Show current environment state.", invoke_without_command=True)


@app.callback()
def status(
    provider: str | None = typer.Option(None, "--provider", "-p", help="Show one provider status."),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
) -> None:
    """Snapshot current state of all components."""
    from aidev.services.status import get_status

    result = get_status(provider=provider)
    if json_output:
        import json

        typer.echo(json.dumps(result, indent=2, default=str))
    else:
        from aidev.cli.formatters.table import print_status_table

        print_status_table(result)
