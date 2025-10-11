from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import computed_field
from typing import List


class Settings(BaseSettings):
	model_config = SettingsConfigDict(
		env_file=".env",
		env_file_encoding="utf-8",
		case_sensitive=False,
		extra="ignore",
	)

	app_name: str = "Výberko API"
	app_env: str = "development"
	app_host: str = "0.0.0.0"
	app_port: int = 8000

	# Postgres parts loaded from env
	postgres_user: str
	postgres_password: str
	postgres_db: str
	postgres_host: str = "db"
	postgres_port: int = 5432

	# CORS origins - comma-separated string
	backend_cors_origins_str: str = "*"

	# JWT settings
	jwt_secret_key: str = "your-secret-key-change-in-production"
	jwt_algorithm: str = "HS256"
	jwt_access_token_expire_minutes: int = 1440  # 24 hours

	sharepoint_site_url: str = ""  # loaded from env
	sharepoint_client_id: str = ""  # loaded from env
	sharepoint_client_secret: str = ""  # loaded from env
	sharepoint_tenant_id: str = ""  # loaded from env
	
	# OpenAI settings
	openai_api_key: str = ""  # loaded from env
	
	# Storage settings
	storage_base_path: str = "/app/storage"  # Base path for file storage
	audio_storage_path: str = "/app/storage/audio"  # Audio files storage

	@computed_field  # type: ignore[misc]
	@property
	def backend_cors_origins(self) -> List[str]:
		"""Parse CORS origins from comma-separated string."""
		if self.backend_cors_origins_str == "*":
			return ["*"]
		return [origin.strip() for origin in self.backend_cors_origins_str.split(",") if origin.strip()]

	@computed_field  # type: ignore[misc]
	@property
	def database_url(self) -> str:
		return (
			f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
			f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
		)


settings = Settings()
