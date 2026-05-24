import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Optional
from rich.console import Console
from rich.table import Table
from config import SESSIONS_DIR

console = Console(legacy_windows=False)


class Session:
    def __init__(self, email: str):
        self.email = email
        slug = hashlib.sha256(email.lower().encode()).hexdigest()[:12]
        self.path = SESSIONS_DIR / f"{slug}.json"
        self._data = self._load()

    def _load(self) -> dict:
        if self.path.exists():
            return json.loads(self.path.read_text(encoding="utf-8"))
        return {
            "email": self.email,
            "started_at": datetime.utcnow().isoformat(),
            "completed_modules": {},
        }

    def _save(self):
        self.path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")

    def is_completed(self, module_name: str) -> bool:
        return module_name in self._data["completed_modules"]

    def mark_completed(self, module_name: str, result: dict):
        self._data["completed_modules"][module_name] = {
            "completed_at": datetime.utcnow().isoformat(),
            "result": result,
        }
        self._save()

    def get_result(self, module_name: str) -> Optional[dict]:
        entry = self._data["completed_modules"].get(module_name)
        return entry["result"] if entry else None

    def print_status(self):
        if not self._data["completed_modules"]:
            console.print(f"[yellow]No scan data found for {self.email}[/yellow]")
            return

        table = Table(title=f"Scan status — {self.email}")
        table.add_column("Module", style="cyan")
        table.add_column("Status")
        table.add_column("Completed at", style="dim")

        for name, entry in self._data["completed_modules"].items():
            status = entry["result"].get("status", "unknown")
            style = {"success": "green", "failed": "red", "manual_required": "yellow"}.get(status, "white")
            table.add_row(name, f"[{style}]{status}[/{style}]", entry["completed_at"])

        console.print(table)
