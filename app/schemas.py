from pydantic import BaseModel, Field
from typing import Optional, List

from app.models import Turn


class CreateSessionRequest(BaseModel):
	user_id: str
	first_message: Optional[str] = None


class CreateSessionResponse(BaseModel):
	session_id: int


class ChatRequest(BaseModel):
	user_id: str
	message: str
	session_id: Optional[int] = None


class ChatResponse(BaseModel):
	session_id: int
	assistant_json: dict
	summary_updated: bool = False


class SessionInfo(BaseModel):
	id: int
	user_id: str
	summary: Optional[str]
	summary_count: Optional[int] = 0
	turn_count: int
	turns: List[Turn]


class ListSessionsResponse(BaseModel):
	sessions: List[SessionInfo]
	turns: List[Turn]
