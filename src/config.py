"""Конфигурация приложения, загружаемая из переменных окружения."""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
	"""Настройки приложения, загружаемые из переменных окружения."""

	MODE: Literal["TEST", "DEV", "LOCAL", "PROD"] = "DEV"
	DB_NAME: str = "booking"
	DB_HOST: str = "localhost"
	DB_PORT: int = 5432
	DB_USER: str = "postgres"
	DB_PASS: str = "postgres"

	REDIS_HOST: str = "localhost"
	REDIS_PORT: int = 6379

	@property
	def redis_url(self) -> str:
		"""Строка подключения к Redis."""
		return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}"

	@property
	def db_url(self) -> str:
		"""Строка подключения к PostgreSQL (asyncpg)."""
		return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

	JWT_SECRET_KEY: str = "dev-secret-key"
	JWT_ALGORITHM: str = "HS256"
	ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

	model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()  # type: ignore
