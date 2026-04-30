from __future__ import annotations

import httpx

from commit_coach.models import OpenAIConfig
from commit_coach.prompt import SYSTEM_PROMPT, build_user_prompt
from commit_coach.providers.base import ProviderError


class OpenAIProvider:
    name = "openai"

    def __init__(self, cfg: OpenAIConfig) -> None:
        self._cfg = cfg

    def generate(self, diff: str, *, n: int = 3) -> str:
        if not self._cfg.api_key:
            raise ProviderError("OpenAI api_key not configured")
        url = f"{self._cfg.base_url.rstrip('/')}/chat/completions"
        payload = {
            "model": self._cfg.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_prompt(diff, n=n)},
            ],
            "temperature": 0.4,
        }
        headers = {"Authorization": f"Bearer {self._cfg.api_key}"}
        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(url, json=payload, headers=headers)
        except httpx.HTTPError as e:
            raise ProviderError(f"OpenAI request failed: {e}") from e
        if resp.status_code != 200:
            raise ProviderError(f"OpenAI returned {resp.status_code}: {resp.text}")
        data = resp.json()
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as e:
            raise ProviderError(f"Unexpected OpenAI response shape: {e}") from e
        if not isinstance(content, str):
            raise ProviderError(f"Unexpected OpenAI content type: {type(content).__name__}")
        return content
