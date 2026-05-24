from modules.brokers.base_broker import BrowserBroker
from modules.base import ModuleResult, Status


class BeenVerifiedModule(BrowserBroker):
    name = "BeenVerified"
    opt_out_url = "https://www.beenverified.com/app/optout/search"

    async def _opt_out(self, email: str, page, dry_run: bool) -> ModuleResult:
        await page.goto(self.opt_out_url, wait_until="domcontentloaded")
        await self._delay()

        return ModuleResult(
            module_name=self.name,
            category=self.category,
            status=Status.MANUAL_REQUIRED,
            findings=["BeenVerified opt-out requires searching by name and state."],
            manual_steps=[
                f"Visit {self.opt_out_url} - search your name, locate your record, and click 'Opt Out'.",
            ],
        )
