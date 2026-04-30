from __future__ import annotations

from typing import Protocol


class ProviderError(Exception):
    """Raised when an LLM provider fails to generate a response."""


class LLMProvider(Protocol):
    name: str

    def generate(self, diff: str, *, n: int = 3) -> str:
        """Return the raw LLM response. Parsing is the caller's responsibility."""
        ...
