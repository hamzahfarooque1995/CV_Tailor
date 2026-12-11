"""Data shapes the API sends and receives (spec section 6)."""

from typing import Literal

from pydantic import BaseModel, Field

JobType = Literal["industry", "academic", "startup", "public_sector", "unknown"]
Seniority = Literal["intern", "entry", "junior", "mid", "senior", "unknown"]


# ---------- Job analysis ----------


class Requirement(BaseModel):
    id: str
    text: str
    kind: Literal["must", "nice"]


class LanguageRequirement(BaseModel):
    language: str
    level: Literal["required", "plus"]


class JobAnalysis(BaseModel):
    title: str
    company: str | None = None
    location: str | None = None
    seniority: Seniority = "unknown"
    job_type: JobType = "unknown"
    requirements: list[Requirement] = []
    keywords: list[str] = []
    languages: list[LanguageRequirement] = []
    deadline: str | None = None


class LanguageCheck(BaseModel):
    needs_attention: bool
    message: str


class AnalyzeJobRequest(BaseModel):
    text: str = Field(min_length=50, max_length=20000, description="The full job ad text.")
    language_check: bool = True


class AnalyzeJobResponse(BaseModel):
    analysis: JobAnalysis
    language_check: LanguageCheck | None = None


# ---------- Rules (guardrails) ----------

RuleType = Literal["pattern", "word", "style", "content"]


class Rule(BaseModel):
    id: str
    type: RuleType
    value: str = Field(
        max_length=500, description="A pattern, a comma-separated word list, or a sentence."
    )
    description: str | None = None
    applies_to: Literal["cv", "cover_letter", "both"] = "both"
    enabled: bool = True
    locked: bool = False


class Violation(BaseModel):
    rule_id: str
    rule_type: RuleType
    match: str
    start: int
    end: int
    message: str


class CheckRulesRequest(BaseModel):
    text: str = Field(max_length=50000)
    rules: list[Rule] | None = None  # None = use the default rule book


class CheckRulesResponse(BaseModel):
    violations: list[Violation]
    needs_ai_check: list[str]  # ids of style/content rules that code cannot check yet
