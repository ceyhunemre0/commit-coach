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
