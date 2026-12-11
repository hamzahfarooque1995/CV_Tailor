"""Step 1 of the pipeline: read a job ad and pull out what the employer wants (spec 5.1)."""

from app.config import Settings
from app.llm.openrouter import LLMError, OpenRouterClient
from app.schemas import JobAnalysis, LanguageCheck

SYSTEM_PROMPT = """You read job advertisements and extract facts from them.
Rules:
- Use only what the ad says. If something is not stated, use null or "unknown".
- requirements: each distinct skill, experience or qualification the ad asks for.
  kind = "must" when required, "nice" when it is a plus, preferred or an advantage.
  Give ids r1, r2, r3 ... in the order they appear.
- keywords: short technical terms and tools from the ad (max 15).
- languages: every human language mentioned, with level "required" or "plus".
- job_type: "academic" for universities, research institutes, PhD or postdoc roles;
  "public_sector" for government or municipal employers; "startup" when the ad
  describes an early-stage company; otherwise "industry".
- deadline: the application deadline as written in the ad, or null.
Answer only with JSON that matches the schema."""

_NULLABLE_STRING = {"type": ["string", "null"]}

JOB_ANALYSIS_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "title",
        "company",
        "location",
        "seniority",
        "job_type",
        "requirements",
        "keywords",
        "languages",
        "deadline",
    ],
    "properties": {
        "title": {"type": "string"},
        "company": _NULLABLE_STRING,
        "location": _NULLABLE_STRING,
        "seniority": {
            "type": "string",
            "enum": ["intern", "entry", "junior", "mid", "senior", "unknown"],
        },
        "job_type": {
            "type": "string",
            "enum": ["industry", "academic", "startup", "public_sector", "unknown"],
        },
        "requirements": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["id", "text", "kind"],
                "properties": {
                    "id": {"type": "string"},
                    "text": {"type": "string"},
                    "kind": {"type": "string", "enum": ["must", "nice"]},
                },
            },
        },
        "keywords": {"type": "array", "items": {"type": "string"}},
        "languages": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["language", "level"],
                "properties": {
                    "language": {"type": "string"},
                    "level": {"type": "string", "enum": ["required", "plus"]},
                },
            },
        },
        "deadline": _NULLABLE_STRING,
    },
}


async def analyze_job(text: str, llm: OpenRouterClient, settings: Settings) -> JobAnalysis:
    raw = await llm.complete_json(
        model=settings.openrouter_model_fast,
        system=SYSTEM_PROMPT,
        user=f"Job advertisement:\n\n{text}",
        schema_name="job_analysis",
        schema=JOB_ANALYSIS_SCHEMA,
        temperature=0.0,
    )
    try:
        return JobAnalysis.model_validate(raw)
    except ValueError as exc:
        raise LLMError("The AI's answer did not match the expected job analysis format.") from exc


def check_languages(analysis: JobAnalysis) -> LanguageCheck:
    """Spec FR-31: warn when a job needs a language other than English. Pure code, no AI."""
    others = [lang for lang in analysis.languages if lang.language.strip().lower() != "english"]
    required = [lang.language for lang in others if lang.level == "required"]
    plus = [lang.language for lang in others if lang.level == "plus"]

    if required:
        return LanguageCheck(
            needs_attention=True,
            message=f"This job requires {', '.join(required)}. Decide whether to continue.",
        )
    if plus:
        return LanguageCheck(
            needs_attention=False,
            message=f"{', '.join(plus)} is listed as a plus, not required. You can go ahead.",
        )
    return LanguageCheck(
        needs_attention=False, message="No language other than English is asked for."
    )
