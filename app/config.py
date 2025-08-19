from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
	model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

	# Server
	app_env: str = Field(default="local")
	app_debug: bool = Field(default=True)
	app_host: str = Field(default="0.0.0.0")
	app_port: int = Field(default=8000)

	# Database
	database_url: str = Field(default="None")

	# Vector store
	vector_backend: str = Field(default="local")  # local or qdrant
	vector_dim: int = Field(default=384)  # all-MiniLM-L6-v2
	vector_top_k: int = Field(default=5)
	vector_min_sim: float = Field(default=0.35)

	# Qdrant
	qdrant_url: Optional[str] = Field(default="None")
	qdrant_api_key: Optional[str] = Field(default="None")
	qdrant_collection: str = Field(default="memories")

	# Vertex AI / Gemini
	google_cloud_project: Optional[str] = Field(default=None)
	google_cloud_location: str = Field(default="us-central1")
	vertex_model_name: str = Field(default="gemini-1.5-pro")
	vertex_embed_model: str = Field(default="text-embedding-004")
	vertex_use: bool = Field(default=False)

	# Prompt budgets
	reply_tokens_max: int = Field(default=250)
	recent_turns_max: int = Field(default=6)
	summarize_every_n_turns: int = Field(default=10)


settings = Settings()
