from pydantic_settings import BaseSettings
from pydantic import field_validator, model_validator
from typing import List


class Settings(BaseSettings):
	app_name: str = "SmartVK API"
	app_env: str = "development"
	app_host: str = "0.0.0.0"
	app_port: int = 8000

	# Postgres parts loaded from env
	postgres_user: str = "smartvk"
	postgres_password: str = "smartvk"
	postgres_db: str = "smartvk"
	postgres_host: str = "db"
	postgres_port: int = 5432

	# Computed database URL (will be set in model validator)
	database_url: str | None = None

	backend_cors_origins: List[str] = ["*"]

	@field_validator("backend_cors_origins", mode="before")
	@classmethod
	def assemble_cors(cls, v):
		if isinstance(v, str):
			return [i.strip() for i in v.split(",") if i.strip()]
		return v

	@model_validator(mode="after")
	def build_database_url(self):
		self.database_url = (
			self.database_url
			or f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
		)
		return self

	class Config:
		env_file = ".env"
		env_file_encoding = "utf-8"


settings = Settings()
