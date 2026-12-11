from typing import Annotated

from fastapi import APIRouter, Depends

from app import __version__
from app.config import Settings, get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health(settings: Annotated[Settings, Depends(get_settings)]) -> dict:
    """Quick check that the backend is running, and whether an AI key is set."""
    return {"status": "ok", "version": __version__, "llm_configured": settings.llm_configured}
