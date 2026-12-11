"""Shared building blocks that routes ask FastAPI to provide.

Tests replace these with fakes, so no real AI calls happen during testing.
"""

from typing import Annotated

from fastapi import Depends

from app.config import Settings, get_settings
from app.llm.openrouter import OpenRouterClient


def get_llm_client(settings: Annotated[Settings, Depends(get_settings)]) -> OpenRouterClient:
    return OpenRouterClient(settings)
