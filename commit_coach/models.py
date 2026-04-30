from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class OpenAIConfig(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    api_key: str | None = None
    model: str = "gpt-4o-mini"
    base_url: str = "https://api.openai.com/v1"


class OllamaConfig(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    base_url: str = "http://localhost:11434"
    model: str = "llama3.1"


class AnthropicConfig(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    api_key: str | None = None
    model: str = "claude-haiku-4-5-20251001"


class Config(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    provider: Literal["openai", "ollama", "anthropic"] = "openai"
    openai: OpenAIConfig = Field(default_factory=OpenAIConfig)
    ollama: OllamaConfig = Field(default_factory=OllamaConfig)
    anthropic: AnthropicConfig = Field(default_factory=AnthropicConfig)


ALLOWED_TYPES: frozenset[str] = frozenset(
    {"feat", "fix", "docs", "refactor", "test", "chore", "perf", "style", "ci", "build"}
)


class Suggestion(BaseModel):
    type: str
    scope: str | None = None
    subject: str
    body: str | None = None

    def format(self) -> str:
        header = (
            f"{self.type}({self.scope}): {self.subject}"
            if self.scope
            else f"{self.type}: {self.subject}"
        )
        if self.body:
            return f"{header}\n\n{self.body}"
        return header
