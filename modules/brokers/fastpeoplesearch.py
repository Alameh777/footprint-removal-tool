from modules.brokers.base_broker import BrowserBroker
from modules.base import ModuleResult, Status


class FastPeopleSearchModule(BrowserBroker):
    name = "FastPeopleSearch"
    opt_out_url = "https://www.fastpeoplesearch.com/removal"

    async def _opt_out(self, email: str, page, dry_run: bool) -> ModuleResult:
        await page.goto(self.opt_out_url, wait_until="domcontentloaded")
        await self._delay()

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
                        actions_taken=["Opt-out request submitted."],
                        manual_steps=["Check your email for a confirmation link from FastPeopleSearch."],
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
