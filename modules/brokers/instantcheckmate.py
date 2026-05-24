from modules.brokers.base_broker import BrowserBroker
from modules.base import ModuleResult, Status


class InstantCheckmateModule(BrowserBroker):
    name = "Instant Checkmate"
    opt_out_url = "https://www.instantcheckmate.com/opt-out/"

    async def _opt_out(self, email: str, page, dry_run: bool) -> ModuleResult:
        await page.goto(self.opt_out_url, wait_until="domcontentloaded")
        await self._delay()

        return ModuleResult(
            module_name=self.name,
            category=self.category,
            status=Status.MANUAL_REQUIRED,
            findings=["Instant Checkmate opt-out requires searching by name."],
            manual_steps=[
                f"Visit {self.opt_out_url} - search your name, select your record, and submit the opt-out.",
            ],
        )
