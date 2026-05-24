import asyncio
import random
from modules.base import BaseModule, ModuleResult, Status
from config import config


class BrowserBroker(BaseModule):
    """Base class for data brokers that require a browser to opt out."""
    category = "broker"
    opt_out_url: str = ""

    async def run(self, email: str, dry_run: bool = False) -> ModuleResult:
        # Called when no browser pool is available (fallback to manual)
        return ModuleResult(
            module_name=self.name,
            category=self.category,
            status=Status.MANUAL_REQUIRED,
            manual_steps=[f"Opt out manually at: {self.opt_out_url}"],
        )

    async def run_with_page(self, email: str, page, dry_run: bool = False) -> ModuleResult:
        try:
            return await self._opt_out(email, page, dry_run)
        except Exception as exc:
            return ModuleResult(
                module_name=self.name,
                category=self.category,
                status=Status.FAILED,
                error=str(exc),
                manual_steps=[f"Manual opt-out: {self.opt_out_url}"],
            )

    async def _opt_out(self, email: str, page, dry_run: bool) -> ModuleResult:
        raise NotImplementedError

    async def _delay(self):
        await asyncio.sleep(random.uniform(config.request_delay_min, config.request_delay_max))
