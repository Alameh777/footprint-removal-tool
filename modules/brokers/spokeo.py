from modules.brokers.base_broker import BrowserBroker
from modules.base import ModuleResult, Status


class SpokeoModule(BrowserBroker):
    name = "Spokeo"
    opt_out_url = "https://www.spokeo.com/optout"

    async def _opt_out(self, email: str, page, dry_run: bool) -> ModuleResult:
        await page.goto(self.opt_out_url, wait_until="domcontentloaded")
        await self._delay()

        # Fill email field
        await page.fill('input[type="email"], input[name="email"]', email)
        await self._delay()

        if dry_run:
            return ModuleResult(
                module_name=self.name, category=self.category,
                status=Status.SUCCESS,
                actions_taken=["[DRY RUN] Would have submitted opt-out form."],
            )

        # Submit
        await page.click('button[type="submit"], input[type="submit"]')
        await page.wait_for_timeout(3000)

        return ModuleResult(
            module_name=self.name,
            category=self.category,
            status=Status.SUCCESS,
            actions_taken=["Opt-out request submitted. Check your email for a confirmation link."],
            manual_steps=["Click the confirmation link in the email Spokeo sends you."],
        )
