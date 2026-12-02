from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import get_session
from app.features.ai_assistant.application.service import AssistantService
from app.features.ai_assistant.infrastructure.openai_provider import OpenAIProvider
from app.features.ai_assistant.infrastructure.repository import SqlAssistantRepository


@lru_cache
def get_openai_provider() -> OpenAIProvider:
    return OpenAIProvider(get_settings())


def get_assistant_service(
    session: Annotated[Session, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AssistantService:
    return AssistantService(
        repository=SqlAssistantRepository(session),
        provider=get_openai_provider(),
        settings=settings,
    )
