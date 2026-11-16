from enum import IntEnum
from math import ceil
from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class StatusCode(IntEnum):
    SUCCESS = 20000
    UNAUTHORIZED = 40301
    FORBIDDEN = 40302
    PARAM_INVALID = 40401
    NOT_FOUND = 40403
    SERVER_ERROR = 50001
    DEPENDENCY_ERROR = 60001


class Result(BaseModel, Generic[T]):
    code: int = StatusCode.SUCCESS
    message: str = "Operation successful"
    data: T | None = None
    requestId: str | None = None


class Page(BaseModel, Generic[T]):
    pageNum: int = Field(ge=1)
    pageSize: int = Field(ge=1)
    total: int = Field(ge=0)
    totalPage: int
    list: list[T]

    @classmethod
    def from_items(cls, items: list[T], page: int, size: int, total: int):
        return cls(pageNum=page, pageSize=size, total=total, totalPage=ceil(total / size), list=items)


class BusinessError(Exception):
    def __init__(self, code: StatusCode, message: str, status: int = 400, cause: Exception | None = None):
        super().__init__(message)
        self.code, self.message, self.status = code, message, status
        self.cause = cause
