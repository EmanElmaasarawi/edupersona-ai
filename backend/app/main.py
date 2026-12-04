import logging
import time

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from api.routes import chat, lessons, sessions
from container import build_services
from core.config import Settings, get_settings
from core.logging import setup_logging
from core.rate_limit import RateLimiter
from domain.exceptions import AppError

logger = logging.getLogger("edupersona")


def error_response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    setup_logging(settings.log_level)
    app = FastAPI(title="EduPersonaAI API", version="1.0.0")
    app.state.lessons, app.state.sessions, app.state.chat = build_services(settings)
    app.state.limiter = RateLimiter(settings.rate_limit_requests, settings.rate_limit_window_seconds)

    @app.middleware("http")
    async def guard_and_log(request: Request, call_next):
        start = time.perf_counter()
        response = None
        if request.method in ("POST", "PUT", "PATCH"):
            length = request.headers.get("content-length")
            if length is None or not length.isdigit():
                response = error_response(411, "length_required", "طول الطلب غير محدد.")
            elif int(length) > settings.max_body_bytes:
                response = error_response(413, "payload_too_large", "حجم الطلب كبير جدا.")
        if response is None:
            try:
                response = await call_next(request)
            except Exception as error:
                logger.error("Unhandled error: %s", type(error).__name__)
                response = error_response(500, "internal_error", "حدث خطأ غير متوقع.")
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        logger.info(
            "%s %s -> %s (%.0f ms)",
            request.method, request.url.path, response.status_code,
            (time.perf_counter() - start) * 1000,
        )
        return response

    # يضاف بعد الـ middleware السابق ليكون الخارجي، فتحمل ردود الأخطاء هيدرز CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origins,
        allow_methods=["GET", "POST", "PATCH"],
        allow_headers=["Content-Type"],
    )

    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, error: AppError):
        return error_response(error.status_code, error.code, error.message)

    @app.exception_handler(RequestValidationError)
    async def handle_validation(_: Request, __: RequestValidationError):
        return error_response(422, "validation_error", "البيانات المرسلة غير صحيحة.")

    @app.exception_handler(HTTPException)
    async def handle_http(_: Request, error: HTTPException):
        return error_response(error.status_code, "http_error", str(error.detail))

    @app.get("/api/health", tags=["Health"])
    def health():
        return {"status": "ok"}

    app.include_router(lessons.router)
    app.include_router(sessions.router)
    app.include_router(chat.router)
    return app


app = create_app()
