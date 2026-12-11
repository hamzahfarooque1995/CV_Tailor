from fastapi import APIRouter, HTTPException

from app.schemas import CheckRulesRequest, CheckRulesResponse, Rule
from app.services.guardrails import DEFAULT_RULES, InvalidRuleError, check_text

router = APIRouter(prefix="/api/v1/rules", tags=["rules"])


@router.get("/defaults", response_model=list[Rule])
def default_rules() -> list[Rule]:
    """The starter rule book. Later this comes from the user's saved rules in the database."""
    return DEFAULT_RULES


@router.post("/check", response_model=CheckRulesResponse)
def check(body: CheckRulesRequest) -> CheckRulesResponse:
    """Test a piece of text against the rule book (the 'Test a sentence' box in Settings)."""
    rules = body.rules if body.rules is not None else DEFAULT_RULES
    try:
        violations, needs_ai = check_text(body.text, rules)
    except InvalidRuleError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return CheckRulesResponse(violations=violations, needs_ai_check=needs_ai)
