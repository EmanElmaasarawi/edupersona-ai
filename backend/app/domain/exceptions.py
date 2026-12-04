class AppError(Exception):
    status_code = 400
    code = "bad_request"
    message = "الطلب غير صحيح."

    def __init__(self, message: str | None = None):
        super().__init__(message or self.message)
        self.message = message or self.message


class LessonNotFound(AppError):
    status_code = 404
    code = "lesson_not_found"
    message = "الدرس غير موجود."


class SectionNotFound(AppError):
    status_code = 404
    code = "section_not_found"
    message = "القسم غير موجود في هذا الدرس."


class SessionNotFound(AppError):
    status_code = 404
    code = "session_not_found"
    message = "الجلسة غير موجودة أو انتهت."


class SessionMismatch(AppError):
    status_code = 409
    code = "session_lesson_mismatch"
    message = "الجلسة لا تخص هذا الدرس."


class InvalidQuestion(AppError):
    status_code = 422
    code = "invalid_question"
    message = "السؤال فارغ أو طويل جدا."


class LLMUnavailable(AppError):
    status_code = 503
    code = "llm_unavailable"
    message = "خدمة الإجابة غير متاحة حاليا، حاول مرة أخرى."
