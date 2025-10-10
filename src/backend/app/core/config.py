from pydantic_settings import BaseSettings
from pydantic import field_validator, computed_field
from typing import List


class Settings(BaseSettings):
	app_name: str = "SmartVK API"
	app_env: str = "development"
	app_host: str = "0.0.0.0"
	app_port: int = 8000

	# Postgres parts loaded from env
	postgres_user: str
	postgres_password: str
	postgres_db: str
	postgres_host: str = "db"
	postgres_port: int = 5432

	backend_cors_origins: List[str] = ["*"]

	@field_validator("backend_cors_origins", mode="before")
	@classmethod
	def assemble_cors(cls, v):
		if isinstance(v, str):
			return [i.strip() for i in v.split(",") if i.strip()]
		return v

	@computed_field  # type: ignore[misc]
	@property
	def database_url(self) -> str:
		return (
			f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
			f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
		)


settings = Settings()
