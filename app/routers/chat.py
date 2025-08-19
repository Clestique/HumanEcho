from fastapi import APIRouter, HTTPException
from sqlmodel import select
from typing import List
from ..schemas import ChatRequest, ChatResponse
from ..db import get_session
from ..models import ChatSession, Turn, Memory
from ..services.embeddings import get_embeddings
from ..services.vectorstore import store
from ..services.prompt_builder import build_prompt
from ..services.llm import LLMClient
from ..services.summarizer import maybe_summarize
from ..services.memory_extractor import extract_memories
from ..config import settings
from ..utils.tokens import estimate_tokens

router = APIRouter()


def _ensure_session(user_id: str, session_id: int | None) -> ChatSession:
	with get_session() as db:
		if session_id is not None:
			s = db.get(ChatSession, session_id)
			if not s:
				raise HTTPException(status_code=404, detail="session not found")
			return s
		s = ChatSession(user_id=user_id)
		db.add(s)
		db.commit()
		db.refresh(s)
		return s


@router.post("/send", response_model=ChatResponse)
def send_chat(payload: ChatRequest) -> ChatResponse:
	# Ensure session
	session = _ensure_session(payload.user_id, payload.session_id)

	# Persist user turn
	with get_session() as db:
		session = db.get(ChatSession, session.id)
		user_turn = Turn(session_id=session.id, role="user", content=payload.message)
		db.add(user_turn)
		session.turn_count += 1
		db.add(session)
		db.commit()

	# Retrieve recent turns
	with get_session() as db:
		turns: List[Turn] = db.exec(
			select(Turn).where(Turn.session_id == session.id).order_by(Turn.created_at.asc())
		).all()
		recent_pairs = [(t.role, t.content) for t in turns[-settings.recent_turns_max * 2 :]]
		session = db.get(ChatSession, session.id)
		session_summary = session.summary or None

	# Retrieve memories for user via vector search
	with get_session() as db:
		mems: List[Memory] = db.exec(select(Memory).where(Memory.user_id == payload.user_id)).all()
		plaintext_mems = [m.content for m in mems]
		texts = plaintext_mems + [payload.message]
		vecs = get_embeddings(texts)
		query_vec = vecs[-1]
		for i, _mem_text in enumerate(plaintext_mems):
			store.upsert(f"mem:{mems[i].id}", vecs[i])
		retrieved = store.search(query_vec, top_k=settings.vector_top_k, min_sim=settings.vector_min_sim)
		retrieved_texts = []
		for iid, _score in retrieved:
			mid = int(iid.split(":")[1])
			for j, m in enumerate(mems):
				if m.id == mid:
					retrieved_texts.append(m.content)
					break

	# Build prompt with budgets
	input_budget = 4096 - settings.reply_tokens_max
	prompt = build_prompt(
		recent_turns=recent_pairs,
		session_summary=session_summary,
		retrieved_memories=retrieved_texts,
		user_message=payload.message,
		max_input_tokens=input_budget,
	)

	# Generate
	llm = LLMClient(
		use_vertex=settings.vertex_use,
		model_name=settings.vertex_model_name,
		project=settings.google_cloud_project,
		location=settings.google_cloud_location,
	)
	assistant_obj = llm.generate_json(prompt, max_output_tokens=settings.reply_tokens_max)

	# Persist assistant turn
	assistant_text = assistant_obj.get("text") if isinstance(assistant_obj, dict) else str(assistant_obj)
	with get_session() as db:
		assistant_turn = Turn(session_id=session.id, role="assistant", content=assistant_text or "")
		db.add(assistant_turn)
		s = db.get(ChatSession, session.id)
		s.turn_count += 1
		db.add(s)
		db.commit()

	# Extract and persist new memories
	facts = extract_memories(llm, payload.message, assistant_text or "")
	if facts:
		with get_session() as db:
			existing = db.exec(select(Memory).where(Memory.user_id == payload.user_id)).all()
			existing_plain = set((m.content or "").strip().lower() for m in existing)
			for fact in facts:
				key = fact.strip().lower()
				if key and key not in existing_plain:
					m = Memory(user_id=payload.user_id, content=fact, importance=0.6)
					db.add(m)
				db.commit()

	# Maybe summarize session to keep prompt small
	with get_session() as db:
		all_turns: List[Turn] = db.exec(select(Turn).where(Turn.session_id == session.id).order_by(Turn.created_at.asc())).all()
		pairs = [(t.role, t.content) for t in all_turns]
		new_summary, updated = maybe_summarize(llm, pairs, session_summary, settings.summarize_every_n_turns)
		if updated and new_summary:
			s = db.get(ChatSession, session.id)
			s.summary = new_summary
			db.add(s)
			db.commit()

	return ChatResponse(session_id=session.id, assistant_json=assistant_obj, summary_updated=bool(updated))
