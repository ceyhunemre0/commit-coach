from __future__ import annotations

import json
import re

from pydantic import ValidationError

from commit_coach.models import ALLOWED_TYPES, Suggestion


class ParseError(Exception):
    """Raised when an LLM response cannot be parsed as a suggestion array."""


_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def parse_response(raw: str) -> list[Suggestion]:
    cleaned = _FENCE_RE.sub("", raw).strip()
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
        if item.get("type") not in ALLOWED_TYPES:
            continue
        subject = item.get("subject", "")
        if not isinstance(subject, str) or len(subject) > 72 or not subject:
            continue
        try:
            suggestions.append(Suggestion.model_validate(item))
        except ValidationError:
            continue
    return suggestions
