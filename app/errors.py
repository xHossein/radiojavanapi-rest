from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from radiojavanapi.exceptions import (
    BrowsePaginationError,
    BrowseResponseError,
    ClientConnectionError,
    ClientError,
    ClientJSONDecodeError,
    ClientLoginRequired,
    ClientTimeoutError,
    InvalidMediaId,
    SessionExpired,
)
from starlette.exceptions import HTTPException as StarletteHTTPException


class ApiError(Exception):
    """Raised by routes for errors that are ours, not the library's."""

    def __init__(self, status: int, code: str, message: str) -> None:
        self.status = status
        self.code = code
        self.message = message


def _envelope(status: int, code: str, message: str, headers: dict | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"error": {"code": code, "message": message, "status": status}},
        headers=headers,
    )

_MAP: list[tuple[type[BaseException], int, str]] = [
    (SessionExpired, 401, "session_expired"),
    (ClientLoginRequired, 401, "login_required"),
    (ClientTimeoutError, 504, "upstream_timeout"),
    (ClientConnectionError, 502, "upstream_unreachable"),
    (ClientJSONDecodeError, 502, "upstream_bad_response"),
    (BrowseResponseError, 502, "upstream_schema_drift"),
    (BrowsePaginationError, 502, "upstream_pagination"),
    (InvalidMediaId, 404, "media_not_found"),
    (ValidationError, 502, "upstream_schema_drift"),
    (ClientError, 502, "upstream_error"),
]


class MediaLookupError(Exception):
    """A media lookup produced nothing usable: treat it as not found."""

def install_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api_error(request: Request, exc: ApiError):
        return _envelope(exc.status, exc.code, exc.message)

    @app.exception_handler(MediaLookupError)
    async def _media_lookup(request: Request, exc: MediaLookupError):
        return _envelope(404, "media_not_found", str(exc) or "media not found")

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(request: Request, exc: StarletteHTTPException):
        code = {
            401: "unauthorized",
            404: "not_found",
            405: "method_not_allowed",
            429: "rate_limited",
        }.get(exc.status_code, "http_error")
        return _envelope(exc.status_code, code, str(exc.detail), getattr(exc, "headers", None))

    @app.exception_handler(RequestValidationError)
    async def _validation_error(request: Request, exc: RequestValidationError):
        first = exc.errors()[0] if exc.errors() else {}
        where = ".".join(str(p) for p in first.get("loc", ())) or "request"
        message = f"{where}: {first.get('msg', 'invalid request')}"
        return _envelope(422, "invalid_request", message)

    @app.exception_handler(Exception)
    async def _unmapped(request: Request, exc: Exception):
        for exc_type, status, code in _MAP:
            if isinstance(exc, exc_type):
                return _envelope(status, code, type(exc).__name__)
        if isinstance(exc, KeyError):
            return _envelope(404, "media_not_found", "media not found")
        return _envelope(500, "internal_error", "Internal server error")
