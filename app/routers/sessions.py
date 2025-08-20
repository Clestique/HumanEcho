from fastapi import APIRouter, HTTPException
from sqlmodel import select
from ..db import get_session
from ..models import ChatSession
from ..schemas import CreateSessionRequest, CreateSessionResponse, ListSessionsResponse, SessionInfo

router = APIRouter()


@router.post("/", response_model=CreateSessionResponse)
def create_session(payload: CreateSessionRequest) -> CreateSessionResponse:
	with get_session() as db:
		sess = ChatSession(user_id=payload.user_id)
		db.add(sess)
		db.commit()
		db.refresh(sess)
		return CreateSessionResponse(session_id=sess.id)


@router.get("/", response_model=ListSessionsResponse)
def list_sessions(user_id: str) -> ListSessionsResponse:
	with get_session() as db:
		res = db.exec(select(ChatSession).where(ChatSession.user_id == user_id).order_by(ChatSession.updated_at.desc())).all()
		return ListSessionsResponse(
			sessions=[
				SessionInfo(id=s.id, user_id=s.user_id, summary=s.summary, turn_count=s.turn_count, turns=s.turns)
				for s in res
			]
		)


@router.get("/{session_id}", response_model=SessionInfo)
def get_session_info(session_id: int) -> SessionInfo:
	with get_session() as db:
		s = db.get(ChatSession, session_id)
		if not s:
			raise HTTPException(status_code=404, detail="session not found")
		return SessionInfo(id=s.id, user_id=s.user_id, summary=s.summary, turn_count=s.turn_count, turns=s.turns)
