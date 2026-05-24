from modules.brokers.base_broker import BrowserBroker
from modules.base import ModuleResult, Status


class WhitepagesModule(BrowserBroker):
    name = "Whitepages"
    opt_out_url = "https://www.whitepages.com/suppression-requests"

    async def _opt_out(self, email: str, page, dry_run: bool) -> ModuleResult:
        await page.goto(self.opt_out_url, wait_until="domcontentloaded")
        await self._delay()

        # Whitepages opt-out is name+address based; email not accepted directly.
        # We land on the opt-out page and surface the manual step.
        return ModuleResult(
            module_name=self.name,
            category=self.category,
            status=Status.MANUAL_REQUIRED,
            findings=["Whitepages opt-out requires searching by name and address, not email."],
            manual_steps=[
                f"Visit {self.opt_out_url} - search for your name and address, then submit the removal request.",
            ],
        )
