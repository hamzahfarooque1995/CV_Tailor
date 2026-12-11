"""Rule checks that code can do with 100% reliability (spec 3.5).

- pattern: a regular expression, such as em dashes
- word: a comma-separated list of banned words or phrases
- style / content: need an AI judge; reported as "needs_ai_check" for now
"""

import regex

from app.schemas import Rule, Violation

PATTERN_TIMEOUT_SECONDS = 0.5  # stops badly written patterns from hanging the server
MAX_PATTERN_LENGTH = 200

DEFAULT_RULES: list[Rule] = [
    Rule(
        id="no-dashes",
        type="pattern",
        value="[—–]",
        description="No em dashes or en dashes",
    ),
    Rule(
        id="banned-words",
        type="word",
        value="passionate, synergy, results-driven",
        description="Ban: passionate, synergy, results-driven",
    ),
    Rule(
        id="verb-first",
        type="style",
        value="Every CV bullet starts with a verb, no 'I'",
        applies_to="cv",
    ),
    Rule(
        id="no-salary-visa",
        type="content",
        value="Do not mention salary or visa status",
    ),
]


class InvalidRuleError(ValueError):
    """A rule cannot be used, for example a broken pattern."""


def compile_pattern(pattern: str) -> regex.Pattern:
    if len(pattern) > MAX_PATTERN_LENGTH:
        raise InvalidRuleError(f"Pattern is longer than {MAX_PATTERN_LENGTH} characters.")
    try:
        return regex.compile(pattern)
    except regex.error as exc:
        raise InvalidRuleError(f"Pattern is not valid: {exc}") from exc


def _word_pattern(words_csv: str) -> regex.Pattern | None:
    words = [w.strip() for w in words_csv.split(",") if w.strip()]
    if not words:
        return None
    alternatives = "|".join(regex.escape(w) for w in words)
    # Whole words only, so "passion" does not match "passionate", and case-insensitive.
    return regex.compile(rf"(?<!\w)(?:{alternatives})(?!\w)", regex.IGNORECASE)


def check_text(text: str, rules: list[Rule]) -> tuple[list[Violation], list[str]]:
    """Return (violations found by code, ids of rules that still need an AI check)."""
    violations: list[Violation] = []
    needs_ai: list[str] = []

    for rule in rules:
        if not rule.enabled:
            continue
        if rule.type in ("style", "content"):
            needs_ai.append(rule.id)
            continue

        compiled = (
            compile_pattern(rule.value) if rule.type == "pattern" else _word_pattern(rule.value)
        )
        if compiled is None:
            continue
        try:
            matches = list(compiled.finditer(text, timeout=PATTERN_TIMEOUT_SECONDS))
        except TimeoutError as exc:
            raise InvalidRuleError(f"Rule '{rule.id}' took too long to check.") from exc

        label = rule.description or rule.value
        for m in matches:
            violations.append(
                Violation(
                    rule_id=rule.id,
                    rule_type=rule.type,
                    match=m.group(0),
                    start=m.start(),
                    end=m.end(),
                    message=f"Breaks rule: {label}",
                )
            )

    violations.sort(key=lambda v: v.start)
    return violations, needs_ai
