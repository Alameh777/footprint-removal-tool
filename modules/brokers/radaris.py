from modules.brokers.base_broker import BrowserBroker
from modules.base import ModuleResult, Status


class RadarisModule(BrowserBroker):
    name = "Radaris"
    opt_out_url = "https://radaris.com/page/how-to-remove"

    async def _opt_out(self, email: str, page, dry_run: bool) -> ModuleResult:
        await page.goto(self.opt_out_url, wait_until="domcontentloaded")
        await self._delay()

        return ModuleResult(
            module_name=self.name,
            category=self.category,
            status=Status.MANUAL_REQUIRED,
            findings=["Radaris removal requires email registration on their site."],
            manual_steps=[
                f"Visit {self.opt_out_url} - create a free Radaris account with your email, "
                "locate your profile, and request removal.",
            ],
        )
