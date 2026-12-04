from fastapi import HTTPException

from app.errors import ApiError


def not_found(what: str, ident: object) -> ApiError:
    return ApiError(404, "not_found", f"{what} '{ident}' was not found")


def bad_request(message: str) -> ApiError:
    return ApiError(400, "bad_request", message)