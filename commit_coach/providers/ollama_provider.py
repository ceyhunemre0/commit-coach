from __future__ import annotations

import httpx

from commit_coach.models import OllamaConfig
from commit_coach.prompt import SYSTEM_PROMPT, build_user_prompt
from commit_coach.providers.base import ProviderError


class OllamaProvider:
    name = "ollama"

    def __init__(self, cfg: OllamaConfig) -> None:
        self._cfg = cfg

    def generate(self, diff: str, *, n: int = 3) -> str:
        url = f"{self._cfg.base_url.rstrip('/')}/api/chat"
        payload = {
            "model": self._cfg.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_prompt(diff, n=n)},
            ],
            "options": {"temperature": 0.4},
        }
        try:
            with httpx.Client(timeout=120.0) as client:
                resp = client.post(url, json=payload)
        except httpx.ConnectError as e:
            raise ProviderError(f"Ollama not reachable at {self._cfg.base_url}: {e}") from e
        except httpx.HTTPError as e:
            raise ProviderError(f"Ollama request failed: {e}") from e
        if resp.status_code != 200:
            raise ProviderError(f"Ollama returned {resp.status_code}: {resp.text}")
        data = resp.json()
        try:
            content = data["message"]["content"]
        except (KeyError, TypeError) as e:
            raise ProviderError(f"Unexpected Ollama response shape: {e}") from e
        if not isinstance(content, str):
            raise ProviderError(f"Unexpected Ollama content type: {type(content).__name__}")
        return content
