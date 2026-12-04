from application.interfaces import LLMClient, Retriever
from application.services.citations import format_answer
from application.services.intent import detect_intent, is_follow_up
from application.services.lesson_service import LessonService
from application.services.session_service import SessionService
from domain.entities import Answer, Chunk, Lesson, Turn
from domain.exceptions import InvalidQuestion, SectionNotFound, SessionMismatch

NOT_FOUND_ANSWER = "لم أجد إجابة لهذا السؤال في مصادر الدرس. جرّب صياغة أخرى أو اسأل عن موضوع من الدرس."
MAX_QUESTION_LENGTH = 500
MAX_HISTORY = 4
MAX_OVERVIEW_CHARS = 12_000
SMALL_TALK = {
    "greeting": "أهلا بك! اسألني أي سؤال عن الدرس، أو اطلب مني تلخيصه.",
    "thanks": "على الرحب والسعة! هل تريد السؤال عن شيء آخر في الدرس؟",
}


def _all_chunks(lesson: Lesson) -> list[Chunk]:
    chunks, size = [], 0
    for s in lesson.sections:
        size += len(s.content)
        if chunks and size > MAX_OVERVIEW_CHARS:
            break
        chunks.append(Chunk(s.id, s.title, s.content, s.source, s.page))
    return chunks


class ChatService:
    def __init__(
        self,
        lessons: LessonService,
        sessions: SessionService,
        retriever: Retriever,
        llm: LLMClient,
        top_k: int = 3,
    ):
        self._lessons = lessons
        self._sessions = sessions
        self._retriever = retriever
        self._llm = llm
        self._top_k = top_k

    def ask(self, session_id: str, lesson_id: str, section_id: str, question: str) -> Answer:
        question = question.strip()
        if not question or len(question) > MAX_QUESTION_LENGTH:
            raise InvalidQuestion()

        session = self._sessions.get(session_id)
        if session.lesson_id != lesson_id:
            raise SessionMismatch()
        lesson = self._lessons.get_lesson(lesson_id)
        if lesson.section(section_id) is None:
            raise SectionNotFound()

        intent = detect_intent(question)
        if intent in SMALL_TALK:
            self._sessions.set_section(session.id, section_id)
            return Answer(text=SMALL_TALK[intent], citations=[], grounded=False)

        history = session.history[-MAX_HISTORY:]
        follow_up = bool(history) and is_follow_up(question)
        # تحويل "طب هو إيه إنجازاته" إلى سؤال مفهوم بدون المحادثة
        query = self._llm.rewrite(question, history) if history else question

        if intent == "overview":
            chunks = _all_chunks(lesson)
        else:
            chunks = self._retriever.retrieve(lesson, query, section_id, self._top_k)
            if not chunks and follow_up:
                chunks = _all_chunks(lesson)

        if chunks:
            answer = format_answer(self._llm.generate(query, chunks, history), chunks)
        else:
            answer = Answer(text=NOT_FOUND_ANSWER, citations=[], grounded=False)

        topic = history[-1].topic if follow_up else question
        session.history = (history + [Turn(question, answer.text, topic)])[-MAX_HISTORY:]
        self._sessions.set_section(session.id, section_id)
        return answer
