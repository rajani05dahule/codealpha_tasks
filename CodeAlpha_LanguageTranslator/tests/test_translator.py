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


# 1. Test translation examples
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

    result = translator.translate_text(
        source,
        "en",
        target,
        session=session,
    )

    assert result == expected

    called_params = session.post.call_args.kwargs["params"]

    assert called_params["from"] == "en"
    assert called_params["to"] == target


# 2. Test supported languages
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


# 3. Test invalid input
@pytest.mark.parametrize("text", ["", "   ", None, 123])
def test_invalid_input(monkeypatch, text):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    with pytest.raises(TranslationInputError):
        translator.translate_text(text)


# 4. Test unsupported source language
def test_unsupported_source_language(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    with pytest.raises(
        TranslationInputError,
        match="Unsupported source",
    ):
        translator.translate_text("Hello", "xx", "hi")


# 5. Test unsupported target language
def test_unsupported_target_language(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    with pytest.raises(
        TranslationInputError,
        match="Unsupported target",
    ):
        translator.translate_text("Hello", "en", "xx")


# 6. Test missing API key
def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("AZURE_TRANSLATOR_KEY", raising=False)

    with pytest.raises(
        TranslationConfigError,
        match="AZURE_TRANSLATOR_KEY",
    ):
        translator.translate_text("Hello", "en", "hi")


# 7. Test network failure
def test_network_failure(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    session = Mock()
    session.post.side_effect = requests.exceptions.ConnectionError(
        "offline"
    )

    with pytest.raises(
        TranslationNetworkError,
        match="Could not connect",
    ):
        translator.translate_text(
            "Hello",
            "en",
            "hi",
            session=session,
        )


# 8. Test timeout
def test_timeout(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    session = Mock()
    session.post.side_effect = requests.exceptions.Timeout("slow")

    with pytest.raises(
        TranslationTimeoutError,
        match="timed out",
    ):
        translator.translate_text(
            "Hello",
            "en",
            "hi",
            session=session,
        )


# 9. Test rate limit
def test_rate_limit(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    session = Mock()
    session.post.return_value = MockResponse(429)

    with pytest.raises(
        TranslationRateLimitError,
        match="rate limit",
    ):
        translator.translate_text(
            "Hello",
            "en",
            "hi",
            session=session,
        )


# 10. Test authentication errors
@pytest.mark.parametrize("status_code", [401, 403])
def test_authentication_error(monkeypatch, status_code):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "bad-key")

    session = Mock()
    session.post.return_value = MockResponse(status_code)

    with pytest.raises(
        TranslationConfigError,
        match="authentication failed",
    ):
        translator.translate_text(
            "Hello",
            "en",
            "hi",
            session=session,
        )


# 11. Test API errors
@pytest.mark.parametrize("status_code", [400, 404, 500, 503])
def test_api_error(monkeypatch, status_code):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    session = Mock()
    session.post.return_value = MockResponse(status_code)

    with pytest.raises(TranslationAPIError):
        translator.translate_text(
            "Hello",
            "en",
            "hi",
            session=session,
        )


# 12. Test invalid API response
def test_invalid_api_payload(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    session = Mock()
    session.post.return_value = MockResponse(
        200,
        {"unexpected": "response"},
    )

    with pytest.raises(
        TranslationAPIError,
        match="invalid response",
    ):
        translator.translate_text(
            "Hello",
            "en",
            "hi",
            session=session,
        )


# 13. Test automatic source language detection
def test_auto_detect_source_language(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    session = Mock()
    session.post.return_value = azure_response("नमस्ते")

    result = translator.translate_text(
        "Hello",
        source_language="auto",
        target_language="hi",
        session=session,
    )

    assert result == "नमस्ते"

    called_params = session.post.call_args.kwargs["params"]

    assert "from" not in called_params
    assert called_params["to"] == "hi"


# 14. Test maximum text length
def test_text_exceeds_maximum_length(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    long_text = "a" * (translator.MAX_TEXT_LENGTH + 1)

    with pytest.raises(
        TranslationInputError,
        match="too long",
    ):
        translator.translate_text(long_text, "en", "hi")


# 15. Test same source and target language
def test_same_source_and_target_language(monkeypatch):
    monkeypatch.setenv("AZURE_TRANSLATOR_KEY", "test-key")

    with pytest.raises(
        TranslationInputError,
        match="must be different",
    ):
        translator.translate_text("Hello", "en", "en")
