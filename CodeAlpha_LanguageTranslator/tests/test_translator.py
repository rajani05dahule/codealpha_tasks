from unittest.mock import Mock

import pytest
import requests

import translator
from translator import (
    TranslationAPIError,
    TranslationConfigError,
    TranslationInputError,
    TranslationNetworkError,
    TranslationRateLimitError,
    TranslationTimeoutError,
)


class MockResponse:
    def __init__(self, status_code, payload=None):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


def azure_response(text):
    return MockResponse(
        200,
        [{"translations": [{"text": text, "to": "hi"}]}],
    )


@pytest.mark.parametrize(
    ("source", "target", "expected"),
    [
        ("Hello", "hi", "नमस्ते"),
        ("Good morning", "hi", "सुप्रभात"),
        ("How are you?", "hi", "आप कैसे हैं?"),
        ("Hello", "mr", "नमस्कार"),
        ("Good morning", "mr", "शुभ प्रभात"),
        ("How are you?", "mr", "तू कसा आहेस?"),
    ],
)
def test_translate_examples(monkeypatch, source, target, expected):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")
    session = Mock()
    session.post.return_value = azure_response(expected)

    result = translator.translate_text(source, "en", target, session=session)

    assert result == expected
    called_params = session.post.call_args.kwargs["params"]
    assert called_params["from"] == "en"
    assert called_params["to"] == target


def test_supported_languages_include_required_entries():
    languages = translator.get_supported_languages()
    assert set(languages.values()) >= {
        "en",
        "hi",
        "mr",
        "fr",
        "de",
        "es",
        "ja",
        "zh-Hans",
    }


@pytest.mark.parametrize("text", ["", "   ", None, 123])
def test_invalid_input(monkeypatch, text):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")
    with pytest.raises(TranslationInputError):
        translator.translate_text(text)


def test_unsupported_source_language(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")
    with pytest.raises(TranslationInputError, match="Unsupported source"):
        translator.translate_text("Hello", "xx", "hi")


def test_unsupported_target_language(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")
    with pytest.raises(TranslationInputError, match="Unsupported target"):
        translator.translate_text("Hello", "en", "xx")


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("AZURE_TRANSLATOR_KEY", raising=False)
    with pytest.raises(TranslationConfigError, match="AZURE_TRANSLATOR_KEY"):
        translator.translate_text("Hello", "en", "hi")


def test_network_failure(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")
    session = Mock()
    session.post.side_effect = requests.exceptions.ConnectionError("offline")

    with pytest.raises(TranslationNetworkError, match="Could not connect"):
        translator.translate_text("Hello", "en", "hi", session=session)


def test_timeout(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")
    session = Mock()
    session.post.side_effect = requests.exceptions.Timeout("slow")

    with pytest.raises(TranslationTimeoutError, match="timed out"):
        translator.translate_text("Hello", "en", "hi", session=session)


def test_rate_limit(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")
    session = Mock()
    session.post.return_value = MockResponse(429)

    with pytest.raises(TranslationRateLimitError, match="rate limit"):
        translator.translate_text("Hello", "en", "hi", session=session)


@pytest.mark.parametrize("status_code", [401, 403])
def test_authentication_error(monkeypatch, status_code):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "bad-key")
    session = Mock()
    session.post.return_value = MockResponse(status_code)

    with pytest.raises(TranslationConfigError, match="authentication failed"):
        translator.translate_text("Hello", "en", "hi", session=session)


@pytest.mark.parametrize("status_code", [400, 404, 500, 503])
def test_api_error(monkeypatch, status_code):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")
    session = Mock()
    session.post.return_value = MockResponse(status_code)

    with pytest.raises(TranslationAPIError):
        translator.translate_text("Hello", "en", "hi", session=session)


def test_invalid_api_payload(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")
    session = Mock()
    session.post.return_value = MockResponse(200, {"unexpected": "response"})

    with pytest.raises(TranslationAPIError, match="invalid response"):
        translator.translate_text("Hello", "en", "hi", session=session)