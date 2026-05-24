import asyncio
from playwright.async_api import async_playwright, Browser
from rich.console import Console
from config import config

console = Console(legacy_windows=False)

_STEALTH_SCRIPT = """
Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
window.chrome = { runtime: {} };
"""


class BrowserPool:
    def __init__(self, concurrency: int):
        self.concurrency = concurrency
        self._semaphore = asyncio.Semaphore(concurrency)
        self._playwright = None
        self._browser: Browser | None = None

    async def start(self):
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=config.browser_headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ],
        )
        console.print(f"[dim]Browser pool started ({self.concurrency} context slots)[/dim]")

    async def stop(self):
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        console.print("[dim]Browser pool stopped.[/dim]")

    async def run_broker(self, broker, email: str, dry_run: bool):
        async with self._semaphore:
            context = await self._browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                ),
                viewport={"width": 1280, "height": 720},
                locale="en-US",
                timezone_id="America/New_York",
            )
            try:
                page = await context.new_page()
                await page.add_init_script(_STEALTH_SCRIPT)
                return await broker.run_with_page(email, page, dry_run)
            finally:
                await context.close()
