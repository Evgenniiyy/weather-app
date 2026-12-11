"""AI weather assistant endpoint."""

from fastapi import APIRouter, Depends

from app.api.deps import get_llm_service
from app.schemas.assistant import AssistantRequest, AssistantResponse
from app.services.llm import LLMService

router = APIRouter(tags=["assistant"])


@router.post("/assistant", response_model=AssistantResponse)
async def assistant(
    payload: AssistantRequest,
    service: LLMService = Depends(get_llm_service),
) -> AssistantResponse:
    """Generate clothing and outlook advice for the supplied weather summary."""
    return await service.advise(payload)
