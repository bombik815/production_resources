from typing import Any
from uuid import UUID


class AppException(Exception):
    """Base exception for all application errors."""

    def __init__(self, message: str, status_code: int = 500, detail: Any = None) -> None:
        self.message = message
        self.status_code = status_code
        self.detail = detail or message
        super().__init__(message)


class NotFoundException(AppException):
    def __init__(self, resource: str, resource_id: UUID | str) -> None:
        super().__init__(
            message=f"{resource} with id={resource_id} not found",
            status_code=404,
            detail=f"{resource} with id={resource_id} not found",
        )


class ConflictException(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, status_code=409, detail=message)


class ValidationException(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, status_code=400, detail=message)
