from sqlmodel import SQLModel, create_engine, Session
from config import settings

# Normalize DB URL for Postgres (psycopg2) and set engine options
_raw_url = settings.database_url
if _raw_url.startswith("postgres://"):
	_db_url = _raw_url.replace("postgres://", "postgresql+psycopg2://", 1)
elif _raw_url.startswith("postgresql://") and "+" not in _raw_url:
	_db_url = _raw_url.replace("postgresql://", "postgresql+psycopg2://", 1)
else:
	_db_url = _raw_url

_connect_args = {"check_same_thread": False} if _db_url.startswith("sqlite") else {}
_engine = create_engine(_db_url, echo=False, pool_pre_ping=True, connect_args=_connect_args)


def init_db() -> None:
	# This will connect and create tables if they are missing
	SQLModel.metadata.create_all(_engine)


def get_session() -> Session:
	return Session(_engine, expire_on_commit=False)
