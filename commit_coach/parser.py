from __future__ import annotations

import json
import re

from pydantic import ValidationError

from commit_coach.models import Suggestion


class ParseError(Exception):
    """Raised when an LLM response cannot be parsed as a suggestion array."""


_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


def _extract_payload(raw: str) -> str:
    match = _FENCE_RE.search(raw)
    if match:
        return match.group(1).strip()
    return raw.strip()


def parse_response(raw: str) -> list[Suggestion]:
    cleaned = _extract_payload(raw)
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ParseError(f"Invalid JSON: {e}") from e
    if not isinstance(data, list):
        raise ParseError("Expected JSON array")
    suggestions: list[Suggestion] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        try:
            suggestions.append(Suggestion.model_validate(item))
        except ValidationError:
            continue
    return suggestions
