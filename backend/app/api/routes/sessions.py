from fastapi import APIRouter, Depends, Request

from api.deps import rate_limit
from api.schemas import ErrorResponse, SessionCreate, SessionOut, SessionUpdate
from domain.entities import Session

router = APIRouter(prefix="/api/sessions", tags=["Sessions"])
NOT_FOUND = {404: {"model": ErrorResponse}}


def _out(session: Session) -> SessionOut:
    return SessionOut(
        session_id=session.id,
        lesson_id=session.lesson_id,
        current_section_id=session.current_section_id,
        created_at=session.created_at,
    )


@router.post(
    "", response_model=SessionOut, status_code=201,
    dependencies=[Depends(rate_limit)], responses=NOT_FOUND,
)
def create_session(body: SessionCreate, request: Request):
    return _out(request.app.state.sessions.create(body.lesson_id))


@router.get("/{session_id}", response_model=SessionOut, responses=NOT_FOUND)
def get_session(session_id: str, request: Request):
    return _out(request.app.state.sessions.get(session_id))


@router.patch("/{session_id}", response_model=SessionOut, responses=NOT_FOUND)
def update_session(session_id: str, body: SessionUpdate, request: Request):
    return _out(request.app.state.sessions.set_section(session_id, body.current_section_id))
