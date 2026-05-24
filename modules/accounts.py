import asyncio
import hashlib
import httpx
from modules.base import BaseModule, ModuleResult, Status

# (name, check_url, exists_status_code, deletion_guide_url)
# These endpoints respond differently when an account exists vs doesn't.
_SERVICES = [
    (
        "GitHub",
        "https://api.github.com/search/users?q={email}+in:email",
        200,
        "https://github.com/settings/admin",
    ),
    (
        "Gravatar",
        "https://www.gravatar.com/avatar/{md5}?d=404",
        200,
        "https://support.gravatar.com/account/data-privacy/",
    ),
    (
        "WordPress.com",
        "https://public-api.wordpress.com/rest/v1/users/{email}",
        200,
        "https://wordpress.com/me/account",
    ),
]


class AccountsModule(BaseModule):
    name = "Account Discovery"
    category = "accounts"

    async def run(self, email: str, dry_run: bool = False) -> ModuleResult:
        md5 = hashlib.md5(email.lower().encode()).hexdigest()
        findings: list[str] = []
        manual_steps: list[str] = []

        async with httpx.AsyncClient(follow_redirects=True, timeout=12) as client:
            tasks = [self._check(client, svc, email, md5) for svc in _SERVICES]
            results = await asyncio.gather(*tasks, return_exceptions=True)

        for svc, found in zip(_SERVICES, results):
            name, _, _, deletion_url = svc
            if found is True:
                findings.append(f"Account found: {name}")
                manual_steps.append(f"Delete {name} account -> {deletion_url}")

        return ModuleResult(
            module_name=self.name,
            category=self.category,
            status=Status.MANUAL_REQUIRED if findings else Status.SUCCESS,
            findings=findings,
            actions_taken=[] if findings else ["No accounts detected on checked services."],
            manual_steps=manual_steps,
        )

    @staticmethod
    async def _check(client: httpx.AsyncClient, svc: tuple, email: str, md5: str) -> bool:
        _, url_template, ok_status, _ = svc
        url = url_template.format(email=email, md5=md5)
        try:
            resp = await client.get(
                url,
                headers={"User-Agent": "DigitalFootprintEraser/0.1"},
            )
            return resp.status_code == ok_status
        except Exception:
            return False
