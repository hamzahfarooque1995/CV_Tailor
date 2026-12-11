import httpx
import pytest

from app.config import get_settings
from app.llm.openrouter import LLMError, OpenRouterClient
from app.main import app
from tests.conftest import make_settings

JOB_TEXT = (
    "Embedded Software Engineer, Example Oy, Helsinki. You have experience with C/C++ on "
    "microcontrollers and RTOS. Embedded Linux is a plus. Fluent Finnish required."
)

AI_ANSWER = {
    "title": "Embedded Software Engineer",
    "company": "Example Oy",
    "location": "Helsinki",
    "seniority": "unknown",
    "job_type": "industry",
    "requirements": [
        {"id": "r1", "text": "C/C++ on microcontrollers", "kind": "must"},
        {"id": "r2", "text": "Embedded Linux", "kind": "nice"},
    ],
    "keywords": ["C", "C++", "RTOS"],
    "languages": [{"language": "Finnish", "level": "required"}],
    "deadline": None,
}


def test_analyze_returns_requirements_and_language_warning(client, use_fake_llm):
    fake = use_fake_llm(AI_ANSWER)
    response = client.post("/api/v1/jobs/analyze", json={"text": JOB_TEXT})
    assert response.status_code == 200
    body = response.json()
    assert body["analysis"]["requirements"][1]["kind"] == "nice"
    assert body["language_check"]["needs_attention"] is True
    assert "Finnish" in body["language_check"]["message"]
    assert fake.calls[0]["schema_name"] == "job_analysis"


def test_language_check_can_be_switched_off(client, use_fake_llm):
    use_fake_llm(AI_ANSWER)
    response = client.post("/api/v1/jobs/analyze", json={"text": JOB_TEXT, "language_check": False})
    assert response.json()["language_check"] is None


def test_too_short_job_text_is_rejected(client, use_fake_llm):
    use_fake_llm(AI_ANSWER)
    assert client.post("/api/v1/jobs/analyze", json={"text": "short"}).status_code == 422


def test_missing_key_gives_clear_503(client):
    app.dependency_overrides[get_settings] = lambda: make_settings(openrouter_api_key=None)
    response = client.post("/api/v1/jobs/analyze", json={"text": JOB_TEXT})
    assert response.status_code == 503
    assert "OPENROUTER_API_KEY" in response.json()["detail"]


def test_bad_ai_answer_gives_502(client, use_fake_llm):
    use_fake_llm({"unexpected": True})
    assert client.post("/api/v1/jobs/analyze", json={"text": JOB_TEXT}).status_code == 502


# ---- The OpenRouter client itself, with a fake network ----


def _client_with(handler) -> OpenRouterClient:
    return OpenRouterClient(make_settings(), transport=httpx.MockTransport(handler))


async def _ask(llm: OpenRouterClient) -> dict:
    return await llm.complete_json(
        model="m", system="s", user="u", schema_name="x", schema={"type": "object"}
    )


@pytest.mark.parametrize(
    "content",
    ['{"ok": true}', '```json\n{"ok": true}\n```'],
)
def test_client_parses_json_with_or_without_fences(content):
    import asyncio

    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["auth"] = request.headers["authorization"]
        seen["url"] = str(request.url)
        return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})

    assert asyncio.run(_ask(_client_with(handler))) == {"ok": True}
    assert seen["auth"] == "Bearer test-key"
    assert seen["url"].endswith("/api/v1/chat/completions")


def test_client_raises_on_http_error():
    import asyncio

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, text="invalid key")

    with pytest.raises(LLMError, match="401"):
        asyncio.run(_ask(_client_with(handler)))
