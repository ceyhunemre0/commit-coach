from __future__ import annotations

from commit_coach.models import Config
from commit_coach.providers.base import LLMProvider, ProviderError

__all__ = ["LLMProvider", "ProviderError", "get_provider"]


def get_provider(cfg: Config) -> LLMProvider:
    raise NotImplementedError(f"Provider {cfg.provider!r} not yet wired")
