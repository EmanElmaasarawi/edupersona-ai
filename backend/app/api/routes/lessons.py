from fastapi import APIRouter, Request

from api.schemas import ErrorResponse, LessonOut, LessonSummary

router = APIRouter(prefix="/api/lessons", tags=["Lessons"])


@router.get("", response_model=list[LessonSummary])
def list_lessons(request: Request):
    return [LessonSummary.model_validate(item) for item in request.app.state.lessons.list_lessons()]


@router.get("/{lesson_id}", response_model=LessonOut, responses={404: {"model": ErrorResponse}})
def get_lesson(lesson_id: str, request: Request):
    return LessonOut.model_validate(request.app.state.lessons.get_lesson(lesson_id))
