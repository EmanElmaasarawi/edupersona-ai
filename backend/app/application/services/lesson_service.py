from application.interfaces import LessonRepository
from domain.entities import Lesson
from domain.exceptions import LessonNotFound


class LessonService:
    def __init__(self, lessons: LessonRepository):
        self._lessons = lessons

    def get_lesson(self, lesson_id: str) -> Lesson:
        lesson = self._lessons.get(lesson_id)
        if lesson is None:
            raise LessonNotFound()
        return lesson

    def list_lessons(self) -> list[Lesson]:
        return self._lessons.list_all()
