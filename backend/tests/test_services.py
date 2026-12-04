from pathlib import Path

import pytest

from app.application.services.chat_service import NOT_FOUND_ANSWER, ChatService
from app.application.services.citations import format_answer
from app.application.services.lesson_service import LessonService
from app.application.services.session_service import SessionService
from app.core.rate_limit import RateLimiter
from app.domain.entities import Chunk
from app.domain.exceptions import InvalidQuestion, LessonNotFound, SessionNotFound
from app.infrastructure.keyword_retriever import KeywordRetriever
from app.infrastructure.lesson_repository import JsonLessonRepository
from app.infrastructure.mock_llm import MockLLMClient
from app.infrastructure.session_repository import InMemorySessionRepository

LESSONS = Path(__file__).resolve().parents[1] / "data" / "lessons"


@pytest.fixture
def services():
    lessons = LessonService(JsonLessonRepository(LESSONS))
    sessions = SessionService(InMemorySessionRepository(), lessons)
    chat = ChatService(lessons, sessions, KeywordRetriever(), MockLLMClient())
    return lessons, sessions, chat


def test_sections_are_ordered(services):
    orders = [s.order for s in services[0].get_lesson("water-cycle").sections]
    assert orders == sorted(orders)


def test_unknown_lesson(services):
    with pytest.raises(LessonNotFound):
        services[1].create("nope")


@pytest.mark.parametrize(
    "question,section",
    [("ما هو التبخر؟", "التبخر والنتح"), ("كيف تتكون السحب؟", "التكثف"),
     ("يعني ايه المياه الجوفية", "التجمع والجريان")],
)
def test_answer_is_cited(services, question, section):
    _, sessions, chat = services
    session = sessions.create("water-cycle")
    answer = chat.ask(session.id, "water-cycle", "intro", question)
    assert answer.grounded
    assert answer.citations[0].section == section
    assert len(sessions.get(session.id).history) == 1


def test_out_of_lesson_question(services):
    _, sessions, chat = services
    session = sessions.create("water-cycle")
    answer = chat.ask(session.id, "water-cycle", "intro", "من اخترع التليفون؟")
    assert answer.text == NOT_FOUND_ANSWER and not answer.citations


def test_invalid_inputs(services):
    chat = services[2]
    with pytest.raises(InvalidQuestion):
        chat.ask("x", "water-cycle", "intro", "   ")
    with pytest.raises(SessionNotFound):
        chat.ask("x", "water-cycle", "intro", "ما هو التبخر؟")


def test_citation_markers_are_renumbered():
    chunks = [Chunk("a", "أ", "نص", "م", 1), Chunk("b", "ب", "نص", "م", 2)]
    answer = format_answer("معلومة 【٢†L1】 وأخرى [9].", chunks)
    assert "[1]" in answer.text and "[9]" not in answer.text
    assert [c.page for c in answer.citations] == [2]


def test_rate_limiter():
    now = [0.0]
    limiter = RateLimiter(2, 10, clock=lambda: now[0])
    assert limiter.allow("a") and limiter.allow("a")
    assert not limiter.allow("a")
    now[0] = 11
    assert limiter.allow("a")


def test_pdf_arabic_line_is_read_right_to_left():
    pytest.importorskip("pdfplumber")
    from app.infrastructure.pdf_loader import _line

    # حروف "من 53" مرتبة حسب موضعها على الصفحة
    glyphs = [("5", 0), ("3", 10), ("ن", 30), ("م", 40)]
    row = [{"text": t, "x0": x, "x1": x + 10, "size": 20} for t, x in glyphs]
    assert _line(row) == "من 53"


@pytest.mark.parametrize("follow", ["طب هو ايه انجازاته", "طب متى يحدث؟", "اشرحلي عنه كمان"])
def test_follow_up_uses_history(services, follow):
    _, sessions, chat = services
    session = sessions.create("water-cycle")
    chat.ask(session.id, "water-cycle", "intro", "ما هو التبخر؟")
    answer = chat.ask(session.id, "water-cycle", "intro", follow)
    assert answer.grounded
    assert sessions.get(session.id).history[-1].topic == "ما هو التبخر؟"


def test_small_talk_and_overview(services):
    _, sessions, chat = services
    session = sessions.create("water-cycle")
    assert not chat.ask(session.id, "water-cycle", "intro", "السلام عليكم").citations
    assert len(chat.ask(session.id, "water-cycle", "intro", "لخص الدرس").citations) == 5
