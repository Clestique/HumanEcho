from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
	model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore")

	# Server
	app_env: str = Field(default="local")
	app_debug: bool = Field(default=True)
	app_host: str = Field(default="0.0.0.0")
	app_port: int = Field(default=8000)

	# Database
	database_url: str = Field(default="None")

	# Vector store
	vector_backend: str = Field(default="local")  # local or qdrant
	vector_dim: int = Field(default=768)  # gemini text-embedding-004
	vector_top_k: int = Field(default=5)
	vector_min_sim: float = Field(default=0.35)
	vector_top_p: float = Field(default=1.0)  # nucleus proportion of similarity mass (1.0 disables)

	# Qdrant
	qdrant_url: Optional[str] = Field(default="None")
	qdrant_api_key: Optional[str] = Field(default="None")
	qdrant_collection: str = Field(default="memories")

	# Google AI Studio (Gemini) API
	gemini_api_key: Optional[str] = Field(default=None)
	gemini_model_name: str = Field(default="gemini-2.5-flash-lite")
	gemini_embed_model: str = Field(default="text-embedding-004")

	# Prompt budgets
	reply_tokens_max: int = Field(default=250)
	recent_turns_max: int = Field(default=6)
	summarize_every_n_turns: int = Field(default=10)

	# Jina AI API
	jina_api_key: Optional[str] = Field(default=None)
	tidb_database_url: Optional[str] = Field(default=None)


settings = Settings()
