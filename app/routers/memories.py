from fastapi import APIRouter
from typing import List
from sqlmodel import select
from ..db import get_session
from ..models import Memory
from ..services.embeddings import get_embeddings, vector_to_bytes
from ..services.vectorstore import store

router = APIRouter()


@router.get("/")
def list_memories(user_id: str) -> List[dict]:
	with get_session() as db:
		mems = db.exec(select(Memory).where(Memory.user_id == user_id).order_by(Memory.created_at.desc())).all()
		out = []
		for m in mems:
			out.append({"id": m.id, "text": m.content, "importance": m.importance})
		return out


@router.post("/")
def create_memory(user_id: str, text: str, importance: float = 0.5) -> dict:
	with get_session() as db:
		# Compute embedding once at write time and persist
		vec = get_embeddings([text])[0]
		m = Memory(user_id=user_id, content=text, importance=importance, embedding=vector_to_bytes(vec))
		db.add(m)
		db.commit()
		db.refresh(m)
		# Upsert into vector store using stable id
		store.upsert(f"mem:{m.id}", vec)
		return {"id": m.id}
