from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.config import Settings, get_settings
from app.deps import get_llm_client
from app.llm.openrouter import LLMError, LLMNotConfiguredError, OpenRouterClient
from app.schemas import AnalyzeJobRequest, AnalyzeJobResponse
from app.services.job_analysis import analyze_job, check_languages

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])


@router.post("/analyze", response_model=AnalyzeJobResponse)
async def analyze(
    body: AnalyzeJobRequest,
    llm: Annotated[OpenRouterClient, Depends(get_llm_client)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AnalyzeJobResponse:
    """Read a pasted job ad and return its requirements, job type and language check."""
    try:
        analysis = await analyze_job(body.text, llm, settings)
    except LLMNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return AnalyzeJobResponse(
        analysis=analysis,
        language_check=check_languages(analysis) if body.language_check else None,
    )
