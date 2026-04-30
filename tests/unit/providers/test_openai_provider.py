from __future__ import annotations

import httpx
import pytest
from pytest_mock import MockerFixture

from commit_coach.models import Config
from commit_coach.providers import ProviderError, get_provider
from commit_coach.providers.openai_provider import OpenAIProvider


def test_openai_provider_missing_api_key_raises() -> None:
    cfg = Config()
    cfg.openai.api_key = None
    with pytest.raises(ProviderError, match="api_key"):
        OpenAIProvider(cfg.openai).generate("diff")


def test_openai_provider_generate_returns_content(mocker: MockerFixture) -> None:
    cfg = Config()
    cfg.openai.api_key = "sk-test"

    fake_response = httpx.Response(
        200,
        json={
            "choices": [
                {"message": {"content": '[{"type":"feat","scope":null,"subject":"x","body":null}]'}}
            ]
        },
    )
    mocker.patch("httpx.Client.post", return_value=fake_response)

    out = OpenAIProvider(cfg.openai).generate("diff", n=3)
    assert "feat" in out


def test_openai_provider_http_error_wraps(mocker: MockerFixture) -> None:
    cfg = Config()
    cfg.openai.api_key = "sk-test"
    mocker.patch("httpx.Client.post", side_effect=httpx.HTTPError("boom"))
    with pytest.raises(ProviderError):
        OpenAIProvider(cfg.openai).generate("diff")


def test_openai_provider_non_200_wraps(mocker: MockerFixture) -> None:
    cfg = Config()
    cfg.openai.api_key = "sk-test"
    fake_response = httpx.Response(401, json={"error": {"message": "bad key"}})
    mocker.patch("httpx.Client.post", return_value=fake_response)
    with pytest.raises(ProviderError, match="401"):
        OpenAIProvider(cfg.openai).generate("diff")


def test_factory_returns_openai_provider_when_configured() -> None:
    cfg = Config()
    cfg.provider = "openai"
    cfg.openai.api_key = "sk-test"
    provider = get_provider(cfg)
    assert provider.name == "openai"


def test_openai_provider_payload_shape(mocker: MockerFixture) -> None:
    """Pin the request shape so refactors can't silently break the OpenAI contract."""
    cfg = Config()
    cfg.openai.api_key = "sk-test"

    fake_response = httpx.Response(
        200,
        json={"choices": [{"message": {"content": "[]"}}]},
    )
    post_mock = mocker.patch("httpx.Client.post", return_value=fake_response)

    OpenAIProvider(cfg.openai).generate("my-diff", n=4)

    assert post_mock.call_count == 1
    call_args = post_mock.call_args
    url = call_args.args[0] if call_args.args else call_args.kwargs.get("url")
    assert url is not None
    assert url.endswith("/chat/completions")

    payload = call_args.kwargs["json"]
    assert payload["model"] == cfg.openai.model
    assert payload["temperature"] == 0.4
    assert payload["messages"][0]["role"] == "system"
    assert payload["messages"][1]["role"] == "user"
    assert "my-diff" in payload["messages"][1]["content"]

    headers = call_args.kwargs["headers"]
    assert headers["Authorization"] == "Bearer sk-test"


def test_openai_provider_non_string_content_raises(mocker: MockerFixture) -> None:
    """OpenAI may return null content (e.g., when tool_calls used). We must reject it."""
    cfg = Config()
    cfg.openai.api_key = "sk-test"
    fake_response = httpx.Response(
        200,
        json={"choices": [{"message": {"content": None}}]},
    )
    mocker.patch("httpx.Client.post", return_value=fake_response)
    with pytest.raises(ProviderError, match="content type"):
        OpenAIProvider(cfg.openai).generate("diff")


def test_openai_provider_malformed_response_raises(mocker: MockerFixture) -> None:
    """Missing `choices` array must surface as ProviderError, not bare KeyError."""
    cfg = Config()
    cfg.openai.api_key = "sk-test"
    fake_response = httpx.Response(200, json={"unexpected": "shape"})
    mocker.patch("httpx.Client.post", return_value=fake_response)
    with pytest.raises(ProviderError, match="Unexpected OpenAI response shape"):
        OpenAIProvider(cfg.openai).generate("diff")
