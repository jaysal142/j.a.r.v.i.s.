"""
Skill is the base class every capability implements — weather lookups,
reminders, and (Phase 5) device control like the WiZ bulbs are all just
Skill subclasses. This is deliberate: the orchestrator's tool-calling loop
handles all of them identically, so "add home automation" in Phase 5 is
new files here, not new orchestration logic.

Why ABC (not Protocol, unlike llm/base.py): skills share real behavior —
every skill registers itself via the same decorator (registry.py), and we
want `isinstance(x, Skill)` checks to work at runtime when the registry
scans for skill classes. That's exactly what ABC is for: a shared contract
PLUS shared machinery, enforced by actual inheritance.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class SkillResult:
    success: bool
    message: str  # user-facing summary, fed back to the LLM
    data: dict | None = None


class Skill(ABC):
    name: str
    description: str
    parameters_schema: dict  # JSON schema, given to the LLM as a tool definition
    is_destructive: bool = False  # True => orchestrator asks for confirmation first

    @abstractmethod
    async def execute(self, **kwargs) -> SkillResult:
        ...
