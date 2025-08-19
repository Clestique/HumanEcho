from pydantic import BaseModel, Field
from typing import Optional, List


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
	turn_count: int


class ListSessionsResponse(BaseModel):
	sessions: List[SessionInfo]
