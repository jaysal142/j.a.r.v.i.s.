"""
VectorStore interface — swappable between Chroma (our Phase 1 choice),
Qdrant, or anything else later. Same Protocol reasoning as llm/base.py:
purely structural contract, no shared behavior to inherit.
"""

from dataclasses import dataclass
from typing import Protocol


@dataclass
class MemoryHit:
    id: str
    text: str
    metadata: dict
    score: float  # similarity score, higher = more relevant


class VectorStore(Protocol):
    async def upsert(self, id: str, text: str, metadata: dict) -> None:
        ...

    async def query(self, text: str, top_k: int = 5) -> list[MemoryHit]:
        ...
