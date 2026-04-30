from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class OpenAIConfig(BaseModel):
    api_key: str | None = None
    model: str = "gpt-4o-mini"
    base_url: str = "https://api.openai.com/v1"


class OllamaConfig(BaseModel):
    base_url: str = "http://localhost:11434"
    model: str = "llama3.1"


class AnthropicConfig(BaseModel):
    api_key: str | None = None
    model: str = "claude-haiku-4-5-20251001"


class Config(BaseModel):
    provider: Literal["openai", "ollama", "anthropic"] = "openai"
    openai: OpenAIConfig = Field(default_factory=OpenAIConfig)
    ollama: OllamaConfig = Field(default_factory=OllamaConfig)
    anthropic: AnthropicConfig = Field(default_factory=AnthropicConfig)
