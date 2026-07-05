"""Общие схемы ответов API."""

from pydantic import BaseModel, Field


class StatusResponse(BaseModel):
	"""Стандартный ответ со статусом выполнения операции."""

	status: str = Field(default="OK", description="Статус выполнения операции.")


class ErrorResponse(BaseModel):
	"""Унифицированная схема ошибок FastAPI."""

	detail: str = Field(description="Текстовое описание ошибки.")
