import asyncio
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, TimeElapsedColumn
from modules.base import ModuleResult, Status
from core.session import Session

console = Console(legacy_windows=False)


class Orchestrator:
    def __init__(self, email: str, concurrency: int, resume: bool, dry_run: bool):
        self.email = email
        self.concurrency = concurrency
        self.resume = resume
        self.dry_run = dry_run
        self.session = Session(email)

    def _load_modules(self):
        from modules.breaches import BreachesModule
        from modules.accounts import AccountsModule
        from modules.google_removal import GoogleRemovalModule
        from modules.brokers import ALL_BROKERS
        return [BreachesModule(), AccountsModule(), GoogleRemovalModule(), *ALL_BROKERS]

    async def _run_module(self, module, browser_pool, semaphore, progress, task_id) -> ModuleResult:
        # Restore from session if resuming
        if self.resume and self.session.is_completed(module.name):
            result_dict = self.session.get_result(module.name)
            result_dict["status"] = Status(result_dict["status"])
            progress.advance(task_id)
            return ModuleResult(**result_dict)

        async with semaphore:
            try:
                from modules.brokers.base_broker import BrowserBroker
                if isinstance(module, BrowserBroker) and browser_pool:
                    result = await browser_pool.run_broker(module, self.email, self.dry_run)
                else:
                    result = await module.run(self.email, dry_run=self.dry_run)
            except Exception as exc:
                result = ModuleResult(
                    module_name=module.name,
                    category=module.category,
                    status=Status.FAILED,
                    error=str(exc),
                )

        self.session.mark_completed(module.name, result.to_dict())
        progress.advance(task_id)
        return result

    async def run(self) -> list[ModuleResult]:
        from modules.brokers.base_broker import BrowserBroker
        from browser.pool import BrowserPool

        modules = self._load_modules()
        has_browser_modules = any(isinstance(m, BrowserBroker) for m in modules)

        semaphore = asyncio.Semaphore(self.concurrency)
        browser_pool = None

        if has_browser_modules:
            browser_pool = BrowserPool(concurrency=self.concurrency)
            await browser_pool.start()

        try:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TaskProgressColumn(),
                TimeElapsedColumn(),
                console=console,
            ) as progress:
                task_id = progress.add_task(
                    f"[cyan]Running {len(modules)} modules...",
                    total=len(modules),
                )
                tasks = [
                    self._run_module(m, browser_pool, semaphore, progress, task_id)
                    for m in modules
                ]
                results = await asyncio.gather(*tasks)
        finally:
            if browser_pool:
                await browser_pool.stop()

        return list(results)
