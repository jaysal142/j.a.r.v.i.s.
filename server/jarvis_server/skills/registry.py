"""
Skill auto-discovery. A new skill gets picked up by adding ONE file to
skills/builtin/ (or skills/integrations/) and decorating its class with
@register_skill — no central list to edit.

This is a Phase 2 concern (tool calling isn't built until then), but the
registry mechanism is simple enough to write now while we're scaffolding.
discover_skills() will actually get called from main.py's startup once
Phase 2 needs it.
"""

import importlib
import pkgutil
from typing import Type

from jarvis_server.skills.base import Skill

SKILL_REGISTRY: dict[str, Type[Skill]] = {}


def register_skill(cls: Type[Skill]) -> Type[Skill]:
    SKILL_REGISTRY[cls.name] = cls
    return cls


def discover_skills() -> None:
    """
    Import every module under skills/builtin/ and skills/integrations/ so
    their @register_skill decorators run and populate SKILL_REGISTRY.
    Call this once at app startup (see main.py).
    """
    import jarvis_server.skills.builtin as builtin_pkg
    import jarvis_server.skills.integrations as integrations_pkg

    for pkg in (builtin_pkg, integrations_pkg):
        for _, module_name, _ in pkgutil.iter_modules(pkg.__path__, pkg.__name__ + "."):
            importlib.import_module(module_name)
