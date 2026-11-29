from enum import StrEnum
from math import ceil
from typing import Any, Generic, TypeVar

from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

T = TypeVar("T")
PROBLEM_MEDIA_TYPE = "application/problem+json"


class ErrorCode(StrEnum):
    """Stable machine-readable error codes. The HTTP status carries the error class."""

    BAD_REQUEST = "bad_request", 400, "Bad request"
    UNAUTHORIZED = "unauthorized", 401, "Authentication required"
    FORBIDDEN = "forbidden", 403, "Access denied"
    NOT_FOUND = "not_found", 404, "Resource not found"
    CONFLICT = "conflict", 409, "Resource state conflict"
    VALIDATION_FAILED = "validation_failed", 422, "Request validation failed"
    INTERNAL_ERROR = "internal_error", 500, "Internal server error"
    UPSTREAM_ERROR = "upstream_error", 502, "Upstream service error"

    def __new__(cls, value: str, status: int, title: str):
        member = str.__new__(cls, value)
        member._value_ = value
        member.status = status
        member.title = title
        return member


class Problem(BaseModel):
    """RFC 9457 Problem Details with `code` and `requestId` extension members."""

    type: str = "about:blank"
    title: str
    status: int
    detail: str | None = None
    instance: str | None = None
    code: ErrorCode
    requestId: str | None = None
    errors: list[dict[str, Any]] | None = None


def problem_response(
    code: ErrorCode, *, request_id: str | None, instance: str | None = None, detail: str | None = None,
    status: int | None = None, errors: list[dict[str, Any]] | None = None, headers: dict[str, str] | None = None,
) -> JSONResponse:
    body = Problem(title=code.title, status=status or code.status, detail=detail, instance=instance,
                   code=code, requestId=request_id, errors=errors)
    return JSONResponse(status_code=body.status, content=body.model_dump(mode="json", exclude_none=True),
                        media_type=PROBLEM_MEDIA_TYPE, headers=headers)


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    pageSize: int = Field(ge=1)
    totalPages: int = Field(ge=0)

    @classmethod
    def of(cls, items: list[T], *, page: int, page_size: int, total: int):
        return cls(items=items, total=total, page=page, pageSize=page_size, totalPages=ceil(total / page_size))


class AppError(Exception):
    """An expected rejection (4xx) or a translated internal failure (5xx, with `cause`)."""

    def __init__(self, code: ErrorCode, detail: str | None = None, *, status: int | None = None,
                 cause: Exception | None = None):
        super().__init__(detail or code.title)
        self.code = code
        self.detail = detail
        self.status = status or code.status
        self.cause = cause
