import random
import string
import aiosmtplib
from email.mime.text import MIMEText
from rich.console import Console
from rich.prompt import Prompt
from config import config

console = Console(legacy_windows=False)


def _generate_otp() -> str:
    return "".join(random.choices(string.digits, k=6))


async def _send_otp(email: str, otp: str) -> bool:
    if not config.smtp_user or not config.smtp_password:
        console.print(f"\n[yellow][DEV MODE] OTP for {email}: [bold]{otp}[/bold][/yellow]\n")
        return True

    msg = MIMEText(
        f"Your Digital Footprint Eraser verification code is:\n\n"
        f"  {otp}\n\n"
        f"This code expires in 10 minutes. If you did not request this, ignore this email.",
        "plain",
    )
    msg["Subject"] = f"Verification code: {otp}"
    msg["From"] = config.smtp_user
    msg["To"] = email

    try:
        await aiosmtplib.send(
            msg,
            hostname=config.smtp_host,
            port=config.smtp_port,
            username=config.smtp_user,
            password=config.smtp_password,
            start_tls=True,
        )
        return True
    except Exception as exc:
        console.print(f"[red]Failed to send OTP: {exc}[/red]")
        return False


async def verify_email(email: str) -> bool:
    console.print(f"[bold]Verifying ownership of[/bold] [cyan]{email}[/cyan]")
    otp = _generate_otp()

    console.print("Sending verification code...")
    if not await _send_otp(email, otp):
        return False

    console.print(f"[green]Code sent to {email}[/green]")

    for attempt in range(3):
        entered = Prompt.ask("Enter the 6-digit code")
        if entered.strip() == otp:
            console.print("[green]Email verified.[/green]\n")
            return True
        remaining = 2 - attempt
        if remaining > 0:
            console.print(f"[red]Incorrect. {remaining} attempt(s) remaining.[/red]")

    return False
