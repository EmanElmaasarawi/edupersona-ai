from fastapi import APIRouter, Depends, Request

from api.deps import rate_limit
from api.schemas import ChatRequest, ChatResponse, CitationOut, ErrorResponse

router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post(
    "",
    response_model=ChatResponse,
    dependencies=[Depends(rate_limit)],
    responses={code: {"model": ErrorResponse} for code in (404, 409, 422, 429, 503)},
)
def chat(body: ChatRequest, request: Request):
    answer = request.app.state.chat.ask(
        body.session_id, body.lesson_id, body.section_id, body.question
    )
    return ChatResponse(
        session_id=body.session_id,
        answer=answer.text,
        citations=[CitationOut.model_validate(c) for c in answer.citations],
        grounded=answer.grounded,
    )
