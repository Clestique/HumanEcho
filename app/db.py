from sqlmodel import SQLModel, create_engine, Session
from .config import settings

# Allow SQLite to be used across threads in FastAPI
_engine = create_engine(settings.database_url, echo=False, connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {})


def init_db() -> None:
	SQLModel.metadata.create_all(_engine)


def get_session() -> Session:
	return Session(_engine, expire_on_commit=False)
