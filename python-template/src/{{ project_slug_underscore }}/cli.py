"""Typer CLI."""

import typer
from rich import print

from {{ project_slug_underscore }}.agent import run as run_agent

app = typer.Typer(help="{{ project_description }}", add_completion=False)


@app.command("run")
def run_cmd(task: str = typer.Argument(..., help="Natural-language task.")) -> None:
    """Run a single codegen task."""
    result = run_agent(task)
    print(f"\n[bold]Steps:[/bold] {len(result.steps)}")
    print(f"[bold green]Answer:[/bold green] {result.answer}")
