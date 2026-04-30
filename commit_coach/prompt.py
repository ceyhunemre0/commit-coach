from __future__ import annotations

from commit_coach.models import ALLOWED_TYPES

SYSTEM_PROMPT = (
    "You are a senior engineer writing Conventional Commits.\n"
    "Given a git diff, produce commit message candidates.\n"
    "Each candidate MUST follow: <type>(<scope>): <subject> with optional body.\n"
    f"Allowed types: {', '.join(sorted(ALLOWED_TYPES))}.\n"
    "Subject MUST be at most 72 characters, imperative mood, no trailing period.\n"
    "Body is optional; if present, explain WHY not WHAT.\n"
    "Respond with a JSON array of objects with keys: type, scope, subject, body.\n"
    "Use null for missing scope or body. Output only the JSON array, no prose."
)


def build_user_prompt(diff: str, n: int = 3) -> str:
    return (
        f"Produce {n} candidate commit messages for the following staged diff. "
        f"Return strictly a JSON array of {n} objects.\n\n"
        f"--- DIFF START ---\n{diff}\n--- DIFF END ---"
    )
