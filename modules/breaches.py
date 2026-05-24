import httpx
from modules.base import BaseModule, ModuleResult, Status
from config import config


class BreachesModule(BaseModule):
    name = "HaveIBeenPwned"
    category = "breach"

    async def run(self, email: str, dry_run: bool = False) -> ModuleResult:
        if not config.hibp_api_key:
            return ModuleResult(
                module_name=self.name,
                category=self.category,
                status=Status.SKIPPED,
                error="HIBP_API_KEY not set. Get a free key at https://haveibeenpwned.com/API/Key",
                manual_steps=["Check https://haveibeenpwned.com manually for breach exposure."],
            )

        headers = {
            "hibp-api-key": config.hibp_api_key,
            "User-Agent": "DigitalFootprintEraser/0.1",
        }
        url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}"

        async with httpx.AsyncClient(timeout=15) as client:
            try:
                resp = await client.get(url, headers=headers, params={"truncateResponse": "false"})
            except httpx.RequestError as exc:
                return ModuleResult(
                    module_name=self.name, category=self.category,
                    status=Status.FAILED, error=str(exc),
                )

        if resp.status_code == 404:
            return ModuleResult(
                module_name=self.name, category=self.category,
                status=Status.SUCCESS,
                actions_taken=["No breaches found for this email."],
            )

        if resp.status_code == 401:
            return ModuleResult(
                module_name=self.name, category=self.category,
                status=Status.SKIPPED,
                error="Invalid HIBP API key.",
            )

        if resp.status_code != 200:
            return ModuleResult(
                module_name=self.name, category=self.category,
                status=Status.FAILED,
                error=f"HIBP returned HTTP {resp.status_code}",
            )

        breaches = resp.json()
        findings = [
            f"{b['Name']} ({b['BreachDate']}) - exposed: {', '.join(b['DataClasses'][:4])}"
            for b in breaches
        ]
        manual_steps = [
            f"Change your password on each breached service ({len(breaches)} total).",
            f"Full list: https://haveibeenpwned.com/account/{email}",
        ]

        return ModuleResult(
            module_name=self.name,
            category=self.category,
            status=Status.MANUAL_REQUIRED,
            findings=findings,
            manual_steps=manual_steps,
        )
