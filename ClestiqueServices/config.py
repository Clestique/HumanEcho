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
	dim: int = Field(default=3072)  # text-embedding-3-large dimensions
	top_k: int = Field(default=5)
	min_similarity: float = Field(default=0.35)
	top_p: float = Field(default=1.0)  # nucleus proportion of similarity mass (1.0 disables)

	# Google AI Studio (Gemini) API
	gemini_api_key: Optional[str] = Field(default=None)
	gemini_model_name: str = Field(default="gemini-2.5-flash-lite")
	gemini_embed_model: str = Field(default="text-embedding-004")

	# OpenAI API (for text-embedding-3-large)
	openai_api_key: Optional[str] = Field(default=None)

	# Qdrant API
	qdrant_url: Optional[str] = Field(default=None)
	qdrant_api_key: Optional[str] = Field(default=None)

	# Prompt budgets
	reply_tokens_max: int = Field(default=250)
	summarize_every_n_turns: int = Field(default=10)

settings = Settings()
