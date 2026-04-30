from __future__ import annotations

import pytest
from pydantic import ValidationError

from commit_coach.models import Suggestion
from commit_coach.parser import ParseError, parse_response


def test_suggestion_format_with_scope_and_body() -> None:
    s = Suggestion(
        type="feat",
        scope="cli",
        subject="add suggest cmd",
        body="adds the suggest command for v0.1",
    )
    assert s.format() == "feat(cli): add suggest cmd\n\nadds the suggest command for v0.1"


def test_suggestion_format_no_scope_no_body() -> None:
    s = Suggestion(type="fix", scope=None, subject="handle empty diff")
    assert s.format() == "fix: handle empty diff"


def test_parse_response_valid_json_array() -> None:
    raw = """[
        {"type": "feat", "scope": "cli", "subject": "add foo", "body": "explains why"},
        {"type": "fix", "scope": null, "subject": "bar", "body": null},
        {"type": "docs", "scope": "readme", "subject": "baz", "body": null}
    ]"""
    result = parse_response(raw)
    assert len(result) == 3
    assert result[0].type == "feat"
    assert result[1].scope is None


def test_parse_response_strips_code_fences() -> None:
    raw = """```json
    [{"type": "feat", "scope": null, "subject": "add x", "body": null}]
    ```"""
    result = parse_response(raw)
    assert len(result) == 1


def test_parse_response_invalid_json_raises() -> None:
    with pytest.raises(ParseError):
        parse_response("not json at all")


def test_parse_response_skips_invalid_entries() -> None:
    raw = """[
        {"type": "feat", "scope": null, "subject": "ok", "body": null},
        {"type": "INVALID_TYPE", "subject": "bad"},
        {"type": "fix", "scope": null, "subject": "also ok", "body": null}
    ]"""
    result = parse_response(raw)
    assert len(result) == 2
    assert result[0].subject == "ok"
    assert result[1].subject == "also ok"


def test_parse_response_subject_too_long_rejected() -> None:
    long_subject = "x" * 100
    raw = f'[{{"type": "feat", "scope": null, "subject": "{long_subject}", "body": null}}]'
    result = parse_response(raw)
    assert result == []


def test_parse_response_handles_preamble_before_fence() -> None:
    inner = '[{"type": "feat", "scope": null, "subject": "add x", "body": null}]'
    raw = f"Here are your suggestions:\n```json\n{inner}\n```\n"
    result = parse_response(raw)
    assert len(result) == 1
    assert result[0].subject == "add x"


def test_parse_response_no_fence_works() -> None:
    raw = '[{"type":"feat","scope":null,"subject":"add x","body":null}]'
    result = parse_response(raw)
    assert len(result) == 1


def test_parse_response_non_list_top_level_raises() -> None:
    with pytest.raises(ParseError):
        parse_response('{"foo": 1}')


def test_parse_response_empty_list_returns_empty() -> None:
    assert parse_response("[]") == []


def test_suggestion_rejects_invalid_type_directly() -> None:
    with pytest.raises(ValidationError):
        Suggestion(type="bogus", scope=None, subject="x", body=None)  # type: ignore[arg-type]


def test_suggestion_rejects_overlong_subject_directly() -> None:
    with pytest.raises(ValidationError):
        Suggestion(type="feat", scope=None, subject="x" * 100, body=None)


def test_suggestion_rejects_subject_with_newline() -> None:
    with pytest.raises(ValidationError):
        Suggestion(type="feat", scope=None, subject="a\nb", body=None)


def test_suggestion_rejects_empty_subject() -> None:
    with pytest.raises(ValidationError):
        Suggestion(type="feat", scope=None, subject="", body=None)
