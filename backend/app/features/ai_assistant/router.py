from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.features.ai_assistant.application.service import AssistantService
from app.features.ai_assistant.dependencies import get_assistant_service
from app.features.ai_assistant.schemas import AssistantAnswer, AssistantQuestion

router = APIRouter()


@router.post("/ask", response_model=AssistantAnswer)
def ask_assistant(
    payload: AssistantQuestion,
    request: Request,
    assistant: Annotated[AssistantService, Depends(get_assistant_service)],
) -> AssistantAnswer:
    client_address = request.client.host if request.client else "unknown"
    return assistant.answer(
        payload,
        client_address,
        request_id=getattr(request.state, "request_id", None),
    )
