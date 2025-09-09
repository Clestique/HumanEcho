from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


class ChatSession(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	user_id: str
	created_at: datetime = Field(default_factory=datetime.utcnow)
	updated_at: datetime = Field(default_factory=datetime.utcnow)
	summary: Optional[str] = None
	summary_count: Optional[int] = 0
	turn_count: int = 0

	# emotional_profile: Optional[str] = None
	# unresolved_threads: Optional[str] = None
	# style_preferences: Optional[str] = None

	turns: list["Turn"] = Relationship(back_populates="session")


class Turn(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	session_id: int = Field(foreign_key="chatsession.id")
	role: str  # "user" or "assistant"
	content: str
	created_at: datetime = Field(default_factory=datetime.utcnow)

	session: Optional[ChatSession] = Relationship(back_populates="turns")


class Memory(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	user_id: str
	created_at: datetime = Field(default_factory=datetime.utcnow)
	updated_at: datetime = Field(default_factory=datetime.utcnow)
	# Memory text content (plaintext)
	content: str
	# Plaintext metadata fields (minimal)
	source: str = "extracted"
	importance: float = 0.5
	# Cached embedding for retrieval (optional)
	embedding: Optional[bytes] = None
