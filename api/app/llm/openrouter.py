"""A small client for OpenRouter's chat completions API.

We only ask for structured JSON answers, so every AI step returns data we can
check with code before using it.
"""

import json
from typing import Any

import httpx

from app.config import Settings


class LLMError(Exception):
    """The AI service failed or returned something we could not use."""


class LLMNotConfiguredError(LLMError):
    """No OpenRouter key is set."""


def _strip_code_fence(text: str) -> str:
    """Some models wrap JSON in ```json ... ``` even when asked not to."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else ""
        if cleaned.rstrip().endswith("```"):
            cleaned = cleaned.rstrip()[:-3]
    return cleaned.strip()


class OpenRouterClient:
    def __init__(self, settings: Settings, transport: httpx.AsyncBaseTransport | None = None):
        self._settings = settings
        self._transport = transport  # tests pass a fake transport here

    async def complete_json(
        self,
        *,
        model: str,
        system: str,
        user: str,
        schema_name: str,
        schema: dict[str, Any],
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        """Send one request and return the model's answer as a Python dict."""
        if not self._settings.llm_configured:
            raise LLMNotConfiguredError(
                "OpenRouter key is not set. Add OPENROUTER_API_KEY to api/.env and restart."
            )

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temperature,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": schema_name, "strict": True, "schema": schema},
            },
            # Only route to providers that support structured output.
            "provider": {"require_parameters": True},
        }
        headers = {
            "Authorization": f"Bearer {self._settings.openrouter_api_key}",
            "HTTP-Referer": self._settings.openrouter_app_url,
            "X-Title": self._settings.openrouter_app_title,
        }

        try:
            async with httpx.AsyncClient(
                base_url=self._settings.openrouter_base_url,
                timeout=self._settings.llm_timeout_seconds,
                transport=self._transport,
            ) as client:
                response = await client.post("/chat/completions", json=payload, headers=headers)
        except httpx.HTTPError as exc:
            raise LLMError(f"Could not reach OpenRouter: {exc}") from exc

        if response.status_code != 200:
            raise LLMError(f"OpenRouter error {response.status_code}: {response.text[:300]}")

        try:
            content = response.json()["choices"][0]["message"]["content"]
            return json.loads(_strip_code_fence(content))
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise LLMError("OpenRouter returned an answer that is not valid JSON.") from exc
