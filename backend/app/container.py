"""نقطة التجميع الوحيدة التي تربط طبقة التطبيق بالتنفيذ الفعلي."""
from application.services.chat_service import ChatService
from application.services.lesson_service import LessonService
from application.services.session_service import SessionService
from core.config import Settings
from infrastructure.keyword_retriever import KeywordRetriever
from infrastructure.lesson_repository import JsonLessonRepository
from infrastructure.session_repository import InMemorySessionRepository


def build_services(settings: Settings):
    lessons = LessonService(JsonLessonRepository(settings.lessons_dir))
    sessions = SessionService(InMemorySessionRepository(), lessons)

    if settings.retriever == "chroma":
        from infrastructure.chroma_retriever import ChromaRetriever

        retriever = ChromaRetriever(settings.chroma_dir, settings.embedding_model)
    else:
        retriever = KeywordRetriever()

    if settings.llm_provider == "groq":
        from infrastructure.groq_llm import GroqLLMClient

        llm = GroqLLMClient(
            settings.groq_api_key.get_secret_value(),
            settings.groq_model,
            settings.groq_timeout_seconds,
        )
    

    chat = ChatService(lessons, sessions, retriever, llm, settings.top_k)
    return lessons, sessions, chat
