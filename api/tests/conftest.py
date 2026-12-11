"""Test helpers. No test ever calls the real OpenRouter service."""

from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.deps import get_llm_client
from app.main import app


class FakeLLM:
    """Pretends to be the AI: returns a fixed answer and remembers what it was asked."""

    def __init__(self, answer: dict[str, Any]):
        self.answer = answer
        self.calls: list[dict[str, Any]] = []

    async def complete_json(self, **kwargs: Any) -> dict[str, Any]:
        self.calls.append(kwargs)
        return self.answer


def make_settings(**overrides: Any) -> Settings:
    # _env_file=None: ignore any real api/.env on the developer's computer.
    values: dict[str, Any] = {"openrouter_api_key": "test-key", **overrides}
    return Settings(_env_file=None, **values)


@pytest.fixture
def client():
    app.dependency_overrides[get_settings] = lambda: make_settings()
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def use_fake_llm():
    def _install(answer: dict[str, Any]) -> FakeLLM:
        fake = FakeLLM(answer)
        app.dependency_overrides[get_llm_client] = lambda: fake
        return fake

    return _install
