"""Human-in-the-loop approval gate."""
from __future__ import annotations

from rich.console import Console
from rich.prompt import Prompt

from src.state import CrewState

console = Console()


def approval_node(state: CrewState) -> dict:
    """
    Presents the draft report to the human and asks for approval.
    This node runs BEFORE the graph's interrupt_before=['approval'] breakpoint,
    or AFTER resume — see graph.py for the pattern.

    When called via `graph.invoke`, execution pauses here (via interrupt_before).
    The CLI resumes after collecting human input, updating state with
    `approved` and optional `feedback`.
    """
    console.print("[bold yellow]CHECKPOINT: awaiting human approval ⏳[/bold yellow]")
    # The node itself is a no-op — the real interaction happens in main.py
    # between graph.invoke() calls using interrupt_before.
    return {}


def collect_human_decision(report: str, word_count: int) -> tuple[bool, str]:
    """Prompt the human to approve, reject, or request revisions."""
    console.rule("[bold]Draft Report Ready for Review[/bold]")
    console.print(report[:1500] + ("..." if len(report) > 1500 else ""))
    console.rule(f"[dim]{word_count} words — first 1500 chars shown[/dim]")

    choice = Prompt.ask(
        "\n[bold]Decision[/bold] — [green]a[/green]pprove / [red]r[/red]eject / re[yellow]v[/yellow]ise",
        choices=["a", "r", "v"],
        default="a",
    )

    if choice == "a":
        return True, ""
    if choice == "r":
        return False, "REJECTED"
    feedback = Prompt.ask("Enter feedback for the Writer")
    return False, feedback
