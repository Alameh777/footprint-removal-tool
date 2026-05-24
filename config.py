import os
from pathlib import Path
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path.home() / ".footprint"
SESSIONS_DIR = BASE_DIR / "sessions"
REPORTS_DIR = BASE_DIR / "reports"

for _d in [BASE_DIR, SESSIONS_DIR, REPORTS_DIR]:
    _d.mkdir(parents=True, exist_ok=True)


class Config(BaseModel):
    hibp_api_key: str = os.getenv("HIBP_API_KEY", "")
    smtp_host: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_user: str = os.getenv("SMTP_USER", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    browser_headless: bool = os.getenv("BROWSER_HEADLESS", "true").lower() == "true"
    request_delay_min: float = float(os.getenv("REQUEST_DELAY_MIN", "1.5"))
    request_delay_max: float = float(os.getenv("REQUEST_DELAY_MAX", "4.0"))


config = Config()
