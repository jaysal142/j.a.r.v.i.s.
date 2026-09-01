"""
The LLMBackend interface. Every inference engine we ever plug in
(llama.cpp+Vulkan today, anything else later) implements this shape.
The orchestrator (core/orchestrator.py) only ever imports THIS file,
never a concrete backend directly — that's what makes swapping backends
a config change instead of a rewrite.

Why `Protocol` instead of `ABC` here: Python has two common ways to define
an interface.
  - ABC (abstract base class): concrete classes must explicitly inherit
    from it (`class LlamaCppBackend(LLMBackend):`). Enforced at runtime.
  - Protocol (structural typing, "duck typing" made explicit): a class
    satisfies the interface just by having the right methods/signatures,
    no inheritance required. Checked by your type checker (mypy/pyright),
    not at runtime.

We use Protocol for backends because it's a purely structural contract —
there's no shared behavior we want a base class to provide (no default
method implementations), just a shape every backend must match. Protocol
also means a backend class doesn't have to know about jarvis_server at
all to satisfy the interface, which keeps things loosely coupled.

Contrast this with skills/base.py, where we DO use ABC — skills share
real behavior (registration), so inheritance earns its keep there.
"""

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class Message:
    role: str  # "system" | "user" | "assistant" | "tool"
    content: str


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters_schema: dict


@dataclass
class ToolCall:
    name: str
    arguments: dict


@dataclass
class LLMResponse:
    content: str
    tool_calls: list[ToolCall] = field(default_factory=list)


class LLMBackend(Protocol):
    async def load(self) -> None:
        """Load the model into VRAM. No-op if already loaded."""
        ...

    async def unload(self) -> None:
        """Release the model from VRAM."""
        ...

    async def is_loaded(self) -> bool:
        ...

    async def generate(
        self,
        messages: list[Message],
        tools: list[ToolSpec] | None = None,
    ) -> LLMResponse:
        """Send a conversation to the model, get back a response
        (and possibly tool calls the orchestrator needs to handle)."""
        ...
