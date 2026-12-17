# Language Translator

A Streamlit language translator for the CodeAlpha Artificial Intelligence Internship. The app keeps translation logic in `translator.py` and uses Azure AI Translator for official REST API access.

## Supported languages

- English
- Hindi
- Marathi
- French
- German
- Spanish
- Japanese
- Chinese (Simplified)

Azure's live language catalog includes both Hindi (`hi`) and Marathi (`mr`).

## Provider

This project uses **Azure AI Translator**:

- Official Microsoft REST API
- No unofficial Google Translate scraping
- F0 free tier: 2 million characters per month for standard translation
- Paid S1 tier available for additional usage
- Language catalog, pricing, and API behavior can change; check Microsoft's current documentation before deployment

Azure account/resource setup requires an Azure subscription and an API key. Microsoft may perform account identity or billing verification while creating the account or resource. The F0 resource itself can be used without purchasing S1; do not add a payment method unless you deliberately choose an Azure account or tier that requires one. This project does not enforce or include that account setup.

## Installation

Create and activate a virtual environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Azure configuration

Create a single-service **Translator** resource in Azure, select the F0 pricing tier if available, and copy its key and endpoint. Then set environment variables in PowerShell:

```powershell
$env:AZURE_TRANSLATOR_KEY = "your-key"
$env:AZURE_TRANSLATOR_ENDPOINT = "https://api.cognitive.microsofttranslator.com"
$env:AZURE_TRANSLATOR_REGION = "your-resource-region"
```

`AZURE_TRANSLATOR_REGION` is optional for a global or single-service resource, but is required for multi-service or regional resources. The endpoint may also be a resource endpoint such as `https://<resource-name>.cognitiveservices.azure.com`.

Never commit API keys or add them to `app.py`.

## Run the app

```powershell
streamlit run app.py
```

## Tests

The automated tests use mocked HTTP responses and do not access Azure or the internet.

```powershell
python -m pytest tests -v
```

The test suite covers the requested Hindi and Marathi examples, supported language mappings, invalid input, unsupported languages, missing credentials, network failures, timeouts, rate limits, authentication failures, server failures, and malformed responses.

## Limitations

- Translation accuracy is determined by Azure and is not guaranteed.
- The free-tier quota and Azure account requirements may change.
- Requests are subject to Azure timeouts, HTTP 429 rate/usage limits, authentication settings, and service availability.
- A maximum of 50,000 characters is validated locally; Azure may apply additional request and usage limits.
- This app does not cache translations or manage a retry queue.