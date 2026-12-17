import os

import requests


SUPPORTED_LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Marathi": "mr",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Japanese": "ja",
    "Chinese": "zh-Hans",
}

MAX_TEXT_LENGTH = 50_000
DEFAULT_TIMEOUT_SECONDS = 10


class TranslationError(Exception):
    """Base exception for translation failures."""


class TranslationConfigError(TranslationError):
    """Raised when provider configuration is missing or invalid."""


class TranslationInputError(TranslationError):
    """Raised when input text or language selections are invalid."""


class TranslationNetworkError(TranslationError):
    """Raised when the provider cannot be reached."""


class TranslationTimeoutError(TranslationNetworkError):
    """Raised when the provider request times out."""


class TranslationRateLimitError(TranslationError):
    """Raised when the provider rate limit or quota is exceeded."""


class TranslationAPIError(TranslationError):
    """Raised for provider response and server failures."""


def get_supported_languages():
    """Return the languages supported by the app and Azure Translator."""
    return SUPPORTED_LANGUAGES.copy()


def _get_endpoint():
    endpoint = os.getenv(
        "AZURE_TRANSLATOR_ENDPOINT",
        "https://api.cognitive.microsofttranslator.com",
    ).strip().rstrip("/")

    if not endpoint:
        raise TranslationConfigError("AZURE_TRANSLATOR_ENDPOINT is empty.")

    if endpoint.endswith("/translate"):
        return endpoint
    if "/translator/text/v3.0" in endpoint:
        return f"{endpoint}/translate"
    return f"{endpoint}/translate"


def translate_text(
    text,
    source_language="auto",
    target_language="en",
    timeout=DEFAULT_TIMEOUT_SECONDS,
    session=None,
):
    """Translate text with Azure AI Translator."""
    if not isinstance(text, str) or not text.strip():
        raise TranslationInputError("Please enter text to translate.")

    text = text.strip()
    if len(text) > MAX_TEXT_LENGTH:
        raise TranslationInputError(
            f"Text is too long. Maximum length is {MAX_TEXT_LENGTH:,} characters."
        )

    supported_codes = set(SUPPORTED_LANGUAGES.values())
    if source_language != "auto" and source_language not in supported_codes:
        raise TranslationInputError(
            f"Unsupported source language: {source_language}"
        )
    if not target_language or target_language not in supported_codes:
        raise TranslationInputError(
            f"Unsupported target language: {target_language}"
        )
    if source_language != "auto" and source_language == target_language:
        raise TranslationInputError(
            "Source and target languages must be different."
        )

    api_key = os.getenv("AZURE_TRANSLATOR_KEY", "").strip()
    if not api_key:
        raise TranslationConfigError(
            "Azure Translator is not configured. Set AZURE_TRANSLATOR_KEY."
        )

    try:
        endpoint = _get_endpoint()
    except TranslationConfigError:
        raise

    params = {"api-version": "3.0", "to": target_language}
    if source_language != "auto":
        params["from"] = source_language

    headers = {
        "Ocp-Apim-Subscription-Key": api_key,
        "Content-Type": "application/json",
    }
    region = os.getenv("AZURE_TRANSLATOR_REGION", "").strip()
    if region:
        headers["Ocp-Apim-Subscription-Region"] = region

    http = session or requests
    try:
        response = http.post(
            endpoint,
            params=params,
            headers=headers,
            json=[{"Text": text}],
            timeout=timeout,
        )
    except requests.exceptions.Timeout as error:
        raise TranslationTimeoutError(
            "The translation service timed out. Please try again."
        ) from error
    except requests.exceptions.ConnectionError as error:
        raise TranslationNetworkError(
            "Could not connect to the translation service. Check your network."
        ) from error
    except requests.exceptions.RequestException as error:
        raise TranslationNetworkError(
            f"Network error while contacting the translation service: {error}"
        ) from error

    if response.status_code == 429:
        raise TranslationRateLimitError(
            "Translation rate limit or free-tier quota exceeded. Please try later."
        )
    if response.status_code in (401, 403):
        raise TranslationConfigError(
            "Azure Translator authentication failed. Check the API key and region."
        )
    if response.status_code >= 500:
        raise TranslationAPIError(
            f"The translation service returned a server error ({response.status_code})."
        )
    if response.status_code >= 400:
        raise TranslationAPIError(
            f"The translation request was rejected ({response.status_code})."
        )

    try:
        payload = response.json()
        translations = payload[0].get("translations", [])
        translated_text = translations[0].get("text", "")
    except (ValueError, TypeError, IndexError, KeyError, AttributeError) as error:
        raise TranslationAPIError(
            "The translation service returned an invalid response."
        ) from error

    if not translated_text or not translated_text.strip():
        raise TranslationAPIError(
            "The translation service returned no translated text."
        )
    return translated_text.strip()