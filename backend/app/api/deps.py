from fastapi import Request

from domain.exceptions import AppError


class TooManyRequests(AppError):
    status_code = 429
    code = "rate_limited"
    message = "طلبات كثيرة، انتظر قليلا ثم حاول مرة أخرى."


def rate_limit(request: Request) -> None:
    client = request.client.host if request.client else "unknown"
    if not request.app.state.limiter.allow(f"{client}:{request.url.path}"):
        raise TooManyRequests()
