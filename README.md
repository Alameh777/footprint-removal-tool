# Digital Footprint Eraser

A Python CLI that finds and removes your digital footprint from the internet.

## What it does

1. **Verifies your email** — OTP confirmation before any action is taken
2. **Breach scan** — checks HaveIBeenPwned for your email in known data breaches
3. **Account discovery** — detects accounts registered with your email on major platforms
4. **Data broker opt-outs** — automates removal requests to 10+ data broker sites (Spokeo, Whitepages, BeenVerified, and more)
5. **Removal links** — generates direct links to delete your data from Google, Meta, Twitter/X, LinkedIn, and 10+ others
6. **Session state** — if the scan is interrupted, resume it without re-running completed modules
7. **JSON report** — every scan saves a full report to `~/.footprint/reports/`

## Installation

```bash
# Clone
git clone https://github.com/your-username/digital-footprint.git
cd digital-footprint

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -e .

# Install Playwright browsers
playwright install chromium
```

## Configuration

Copy `.env.example` to `.env` and fill in the values:

```bash
copy .env.example .env
```

| Variable | Required | Description |
|---|---|---|
| `HIBP_API_KEY` | Optional | HaveIBeenPwned API key — [get one here](https://haveibeenpwned.com/API/Key) |
| `SMTP_USER` | Optional | Gmail address for sending OTP emails |
| `SMTP_PASSWORD` | Optional | Gmail App Password |
| `BROWSER_HEADLESS` | Optional | `true` (default) or `false` to watch the browser |

> If SMTP is not configured, the OTP prints to your terminal (dev mode).

## Usage

```bash
# Full scan
footprint scan you@example.com

# Dry run (scan only, no opt-out submissions)
footprint scan you@example.com --dry-run

# Resume an interrupted scan
footprint scan you@example.com --resume

# Check status of a previous scan
footprint status you@example.com

# List all supported data brokers
footprint list-brokers
```

## Supported data brokers

Run `footprint list-brokers` to see the full list with opt-out URLs.

| Broker | Automation level |
|---|---|
| Spokeo | Automated (email opt-out) |
| FastPeopleSearch | Automated (email opt-out) |
| USPhonebook | Automated (email opt-out) |
| Intelius | Automated (email opt-out) |
| PeopleFinder | Automated (email opt-out) |
| Whitepages | Manual (name + address search) |
| BeenVerified | Manual (name + state search) |
| Radaris | Manual (requires account) |
| Instant Checkmate | Manual (name search) |
| TruthFinder | Manual (name + state search) |

## Architecture

```
cli.py                   Entry point (click commands)
config.py                Settings loaded from .env
core/
  email_verifier.py      OTP-based email ownership check
  orchestrator.py        Async task runner + session management
  session.py             Persists scan progress to disk (resume support)
  report.py              Rich terminal report + JSON export
modules/
  base.py                BaseModule + ModuleResult contracts
  breaches.py            HaveIBeenPwned breach scan
  accounts.py            Account existence checks
  google_removal.py      Removal/deletion links for major platforms
  brokers/               One file per data broker
browser/
  pool.py                Playwright browser pool (concurrency-limited)
```

## Adding a new broker

Create `modules/brokers/mybroker.py`:

```python
from modules.brokers.base_broker import BrowserBroker
from modules.base import ModuleResult, Status

class MyBrokerModule(BrowserBroker):
    name = "MyBroker"
    opt_out_url = "https://mybroker.com/optout"

    async def _opt_out(self, email, page, dry_run) -> ModuleResult:
        await page.goto(self.opt_out_url)
        await page.fill('input[name="email"]', email)
        if not dry_run:
            await page.click('button[type="submit"]')
        return ModuleResult(
            module_name=self.name, category=self.category,
            status=Status.SUCCESS,
            actions_taken=["Opt-out submitted."],
        )
```

Then add it to `modules/brokers/__init__.py`.

## License

MIT
