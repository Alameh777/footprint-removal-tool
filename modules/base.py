from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Status(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    MANUAL_REQUIRED = "manual_required"
    SKIPPED = "skipped"


@dataclass
class ModuleResult:
    module_name: str
    category: str
    status: Status
    findings: list[str] = field(default_factory=list)
    actions_taken: list[str] = field(default_factory=list)
    manual_steps: list[str] = field(default_factory=list)
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "module_name": self.module_name,
            "category": self.category,
            "status": self.status.value,
            "findings": self.findings,
            "actions_taken": self.actions_taken,
            "manual_steps": self.manual_steps,
            "error": self.error,
        }


class BaseModule(ABC):
    name: str
    category: str

    @abstractmethod
    async def run(self, email: str, dry_run: bool = False) -> ModuleResult:
        ...
