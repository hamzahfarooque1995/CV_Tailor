from app.config import get_settings
from app.main import app
from tests.conftest import make_settings


def test_health_reports_ok_and_key_status(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["llm_configured"] is True


def test_health_without_key(client):
    app.dependency_overrides[get_settings] = lambda: make_settings(openrouter_api_key=None)
    assert client.get("/health").json()["llm_configured"] is False
