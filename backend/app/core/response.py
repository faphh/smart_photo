"""Standard API response helpers."""

from typing import Any, Optional
from pydantic import BaseModel


class ApiResponse(BaseModel):
    code: int = 0
    message: str = "success"
    data: Optional[Any] = None


class PaginatedData(BaseModel):
    total: int
    page: int
    page_size: int
    items: list


def success(data: Any = None, message: str = "success") -> dict:
    return {"code": 0, "message": message, "data": data}


def error(code: int, message: str) -> dict:
    return {"code": code, "message": message, "data": None}


def paginated(items: list, total: int, page: int, page_size: int) -> dict:
    return {
        "code": 0,
        "message": "success",
        "data": {"total": total, "page": page, "page_size": page_size, "items": items},
    }
