import asyncio
import click
from rich.console import Console
from rich.panel import Panel

console = Console(legacy_windows=False)


@click.group()
@click.version_option(version="0.1.0", prog_name="footprint")
def main():
    """Digital Footprint Eraser — remove your data from the internet."""
    pass


@main.command()
@click.argument("email")
@click.option("--concurrency", "-c", default=3, show_default=True, help="Parallel browser contexts.")
@click.option("--resume", is_flag=True, help="Resume a previous interrupted scan.")
@click.option("--dry-run", is_flag=True, help="Scan only — do not submit opt-out requests.")
@click.option("--report-dir", default="~/.footprint/reports", show_default=True)
def scan(email, concurrency, resume, dry_run, report_dir):
    """Scan and erase the digital footprint for EMAIL."""
    asyncio.run(_scan(email, concurrency, resume, dry_run, report_dir))


async def _scan(email, concurrency, resume, dry_run, report_dir):
    from core.email_verifier import verify_email
    from core.orchestrator import Orchestrator
    from core.report import render_report

    console.print(Panel.fit(
        "[bold cyan]Digital Footprint Eraser[/bold cyan]\n"
        "[dim]Your data. Your choice.[/dim]",
        border_style="cyan",
    ))

    if dry_run:
        console.print("[yellow]DRY RUN — no opt-out requests will be submitted.[/yellow]\n")

    if not await verify_email(email):
        console.print("[red]Email verification failed. Aborting.[/red]")
        raise SystemExit(1)

    orchestrator = Orchestrator(
        email=email,
        concurrency=concurrency,
        resume=resume,
        dry_run=dry_run,
    )
    results = await orchestrator.run()
    render_report(results, email, report_dir)


@main.command()
@click.argument("email")
def status(email):
    """Show the status of a previous scan for EMAIL."""
    from core.session import Session
    Session(email).print_status()


@main.command("list-brokers")
def list_brokers():
    """List all supported data brokers."""
    from modules.brokers import ALL_BROKERS
    console.print(f"\n[bold]Supported data brokers:[/bold] {len(ALL_BROKERS)}\n")
    for broker in ALL_BROKERS:
        console.print(f"  [cyan]-[/cyan] {broker.name}  [dim]{broker.opt_out_url}[/dim]")
    console.print()


if __name__ == "__main__":
    main()
