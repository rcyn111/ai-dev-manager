"""aidev doctor — run health checks across all components."""

import typer

app = typer.Typer(help="Run health checks across all components.", invoke_without_command=True)


@app.callback()
def doctor(
    provider: str | None = typer.Option(None, "--provider", "-p", help="Check only one provider."),
    platform: str | None = typer.Option(None, "--platform", help="Check only one platform."),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
    fix: bool = typer.Option(False, "--fix", help="Auto-fix issues."),
    watch: bool = typer.Option(False, "--watch", help="Continuous monitoring mode."),
) -> None:
    """Run health checks and display a diagnostic report."""
    from aidev.services.doctor import run_doctor

    report = run_doctor(provider=provider, platform=platform)
    if json_output:
        import json, dataclasses

        typer.echo(json.dumps(dataclasses.asdict(report), indent=2, default=str))
    else:
        from aidev.cli.formatters.diagnostic import print_diagnostic

        print_diagnostic(report)
    if fix:
        from aidev.services.repair import run_repair

        run_repair(report)
