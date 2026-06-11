from __future__ import annotations

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich import box

from codeforge.core.orchestrator import PhaseResult


class Renderer:
    def __init__(self) -> None:
        self._console = Console()

    def display(self, result: PhaseResult) -> None:
        if result.error:
            self._console.print(f"[red]Error: {result.error}[/red]")
            return

        if result.filtered:
            self._console.print(
                Panel(f"[red]Blocked: {result.filter_reason}[/red]", title="Security")
            )
            return

        if result.response:
            md = Markdown(result.response)
            self._console.print(md)

    def display_status(self, message: str) -> None:
        self._console.print(f"[dim]{message}[/dim]")

    def display_help(self, commands: dict) -> None:
        table = Table(box=box.SIMPLE)
        table.add_column("Command", style="cyan")
        table.add_column("Description")
        for cmd, desc in commands.items():
            table.add_row(cmd, desc)
        self._console.print(table)
