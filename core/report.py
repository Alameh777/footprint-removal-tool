import json
from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from modules.base import ModuleResult, Status

console = Console(legacy_windows=False)

_STATUS_STYLE = {
    Status.SUCCESS: "[green]done[/green]",
    Status.FAILED: "[red]failed[/red]",
    Status.MANUAL_REQUIRED: "[yellow]action needed[/yellow]",
    Status.SKIPPED: "[dim]skipped[/dim]",
}

_CATEGORY_ICON = {
    "breach": "[red]![/red]",
    "accounts": "[blue]@[/blue]",
    "removal": "[yellow]x[/yellow]",
    "broker": "[cyan]B[/cyan]",
}


def render_report(results: list[ModuleResult], email: str, report_dir: str):
    report_path_dir = Path(report_dir).expanduser()
    report_path_dir.mkdir(parents=True, exist_ok=True)

    table = Table(title=f"Scan Report — {email}", box=box.ROUNDED, show_lines=True)
    table.add_column("Module", style="cyan", min_width=22)
    table.add_column("Category", min_width=10)
    table.add_column("Status", min_width=16)
    table.add_column("Findings", justify="right")
    table.add_column("Actions", justify="right")

    totals = {s: 0 for s in Status}
    for r in results:
        totals[r.status] += 1
        icon = _CATEGORY_ICON.get(r.category, "•")
        table.add_row(
            r.module_name,
            f"{icon} {r.category}",
            _STATUS_STYLE[r.status],
            str(len(r.findings)),
            str(len(r.actions_taken)),
        )

    console.print("\n")
    console.print(table)

    # Print all findings
    all_findings = [(r.module_name, f) for r in results for f in r.findings]
    if all_findings:
        console.print(Panel.fit(
            "\n".join(f"[cyan]{name}[/cyan]: {finding}" for name, finding in all_findings),
            title="[bold]Findings[/bold]",
            border_style="cyan",
        ))

    # Print manual steps
    manual = [(r.module_name, step) for r in results for step in r.manual_steps]
    if manual:
        console.print(Panel.fit(
            "\n".join(
                f"[yellow]>[/yellow] [bold]{name}[/bold]\n  {step}"
                for name, step in manual
            ),
            title="[bold yellow]Manual Steps Required[/bold yellow]",
            border_style="yellow",
        ))

    # Summary
    console.print(
        f"\n[bold]Summary:[/bold]  "
        f"[green]{totals[Status.SUCCESS]} done[/green]  "
        f"[yellow]{totals[Status.MANUAL_REQUIRED]} need action[/yellow]  "
        f"[red]{totals[Status.FAILED]} failed[/red]  "
        f"[dim]{totals[Status.SKIPPED]} skipped[/dim]\n"
    )

    # Save JSON
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    report_file = report_path_dir / f"report_{ts}.json"
    report_file.write_text(
        json.dumps(
            {
                "email": email,
                "generated_at": datetime.utcnow().isoformat(),
                "summary": {s.value: totals[s] for s in Status},
                "results": [r.to_dict() for r in results],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    console.print(f"[dim]Full report saved -> {report_file}[/dim]\n")
