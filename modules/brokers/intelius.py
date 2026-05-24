from modules.brokers.base_broker import BrowserBroker
from modules.base import ModuleResult, Status


class InteliusModule(BrowserBroker):
    name = "Intelius"
    opt_out_url = "https://intelius.com/opt-out/"

    async def _opt_out(self, email: str, page, dry_run: bool) -> ModuleResult:
        await page.goto(self.opt_out_url, wait_until="domcontentloaded")
        await self._delay()

        # Try to fill email field if present
        email_field = await page.query_selector('input[type="email"], input[name="email"]')
        if email_field:
            await email_field.fill(email)
            await self._delay()

            if not dry_run:
                submit = await page.query_selector('button[type="submit"], input[type="submit"]')
                if submit:
                    await submit.click()
                    await page.wait_for_timeout(3000)
                    return ModuleResult(
                        module_name=self.name, category=self.category,
                        status=Status.SUCCESS,
                        actions_taken=["Opt-out form submitted."],
                        manual_steps=["Confirm the removal via the email Intelius sends."],
                    )
            else:
                return ModuleResult(
                    module_name=self.name, category=self.category,
                    status=Status.SUCCESS,
                    actions_taken=["[DRY RUN] Would have submitted opt-out."],
                )

        return ModuleResult(
            module_name=self.name,
            category=self.category,
            status=Status.MANUAL_REQUIRED,
            manual_steps=[f"Opt out manually at: {self.opt_out_url}"],
        )
