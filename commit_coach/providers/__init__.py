from __future__ import annotations

from commit_coach.models import Config
from commit_coach.providers.base import LLMProvider, ProviderError
from commit_coach.providers.openai_provider import OpenAIProvider

__all__ = ["LLMProvider", "ProviderError", "get_provider"]


def get_provider(cfg: Config) -> LLMProvider:
    if cfg.provider == "openai":
        return OpenAIProvider(cfg.openai)
    raise ProviderError(f"Provider {cfg.provider!r} not implemented yet")
