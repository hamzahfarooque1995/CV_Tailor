import pytest

from app.schemas import Rule
from app.services.guardrails import DEFAULT_RULES, InvalidRuleError, check_text


def test_em_dash_and_banned_word_are_found():
    text = "I am a Passionate engineer — ready to build firmware."
    violations, needs_ai = check_text(text, DEFAULT_RULES)
    found = {(v.rule_id, v.match) for v in violations}
    assert ("banned-words", "Passionate") in found
    assert ("no-dashes", "—") in found
    assert set(needs_ai) == {"verb-first", "no-salary-visa"}


def test_words_match_whole_words_only():
    rules = [Rule(id="w", type="word", value="passion")]
    violations, _ = check_text("A passionate person with passion.", rules)
    assert [v.match for v in violations] == ["passion"]


def test_phrases_are_supported():
    rules = [Rule(id="w", type="word", value="results-driven, team player")]
    violations, _ = check_text("A results-driven Team Player.", rules)
    assert [v.match for v in violations] == ["results-driven", "Team Player"]


def test_disabled_rules_are_skipped():
    rules = [Rule(id="p", type="pattern", value="!", enabled=False)]
    violations, _ = check_text("Hello!", rules)
    assert violations == []


def test_invalid_pattern_is_rejected():
    with pytest.raises(InvalidRuleError):
        check_text("text", [Rule(id="bad", type="pattern", value="([a-z")])


def test_check_endpoint_uses_default_rules(client):
    response = client.post("/api/v1/rules/check", json={"text": "Synergy matters – a lot."})
    assert response.status_code == 200
    ids = [v["rule_id"] for v in response.json()["violations"]]
    assert ids == ["banned-words", "no-dashes"]


def test_check_endpoint_reports_bad_rule(client):
    response = client.post(
        "/api/v1/rules/check",
        json={"text": "x", "rules": [{"id": "bad", "type": "pattern", "value": "("}]},
    )
    assert response.status_code == 422
