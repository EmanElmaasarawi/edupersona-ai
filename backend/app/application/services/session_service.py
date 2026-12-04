import uuid
from datetime import datetime, timezone

from application.interfaces import SessionRepository
from application.services.lesson_service import LessonService
from domain.entities import Session
from domain.exceptions import SectionNotFound, SessionNotFound


class SessionService:
    def __init__(self, sessions: SessionRepository, lessons: LessonService):
        self._sessions = sessions
        self._lessons = lessons

    def create(self, lesson_id: str) -> Session:
        lesson = self._lessons.get_lesson(lesson_id)
        session = Session(
            id=str(uuid.uuid4()),
            lesson_id=lesson.id,
            current_section_id=lesson.sections[0].id,
            created_at=datetime.now(timezone.utc),
        )
        self._sessions.save(session)
        return session

    def get(self, session_id: str) -> Session:
        session = self._sessions.get(session_id)
        if session is None:
            raise SessionNotFound()
        return session

    def set_section(self, session_id: str, section_id: str) -> Session:
        session = self.get(session_id)
        if self._lessons.get_lesson(session.lesson_id).section(section_id) is None:
            raise SectionNotFound()
        session.current_section_id = section_id
        self._sessions.save(session)
        return session
