from fastapi import APIRouter, HTTPException
from sqlmodel import select
from typing import List
from ..schemas import ChatRequest, ChatResponse
from ..db import get_session
from ..models import ChatSession, Turn, Memory
from ..services.embeddings import get_embeddings, vector_to_bytes
from ..services.vectorstore import store
from ..services.prompt_builder import build_prompt
from ..services.llm import LLMClient
from ..services.summarizer import maybe_summarize
from ..services.memory_extractor import extract_memories
from ..config import settings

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

	# Persist user turn and increment turn_count
	with get_session() as db:
		session = db.get(ChatSession, session.id)
		user_turn = Turn(session_id=session.id, role="user", content=payload.message)
		db.add(user_turn)
		session.turn_count += 1
		db.add(session)
		db.commit()
		
		# Get recent turns for context
		turns: List[Turn] = db.exec(
			select(Turn).where(Turn.session_id == session.id).order_by(Turn.created_at.desc()).limit(settings.recent_turns_max * 2)
		).all()
		turns = list(reversed(turns))
		recent_pairs = [(t.role, t.content) for t in turns]		
		session_summary = session.summary or "No previous context available."

	# Retrieve memories for user via vector search (embed query only)
	with get_session() as db:
		mems: List[Memory] = db.exec(select(Memory).where(Memory.user_id == payload.user_id)).all()
		query_vec = get_embeddings([payload.message])[0]
		retrieved = store.search(query_vec, top_k=settings.vector_top_k, min_sim=settings.vector_min_sim)
		# Optional nucleus/top-p filtering over similarity scores
		if settings.vector_top_p < 1.0 and retrieved:
			total = sum(max(s, 0.0) for _, s in retrieved)
			if total > 0:
				acc = 0.0
				trimmed = []
				for iid, s in retrieved:
					acc += max(s, 0.0)
					trimmed.append((iid, s))
					if acc / total >= settings.vector_top_p:
						break
				retrieved = trimmed
		retrieved_texts = []
		retrieved_ids = set()
		for iid, _score in retrieved:
			try:
				mid = int(iid.split(":")[1])
				retrieved_ids.add(mid)
			except Exception:
				continue
		for m in mems:
			if m.id in retrieved_ids:
				retrieved_texts.append(m.content)

	# Build prompt with budgets
	input_budget = 4096 - settings.reply_tokens_max
	prompt = build_prompt(
		recent_turns=recent_pairs,
		session_summary=session_summary,
		retrieved_memories=retrieved_texts,
		user_message=payload.message,
		max_input_tokens=input_budget,
	)

	# Generate (Google AI Studio via API key)
	llm = LLMClient(api_key=settings.gemini_api_key, model_name=settings.gemini_model_name)
	assistant_obj = llm.generate_json(prompt, max_output_tokens=settings.reply_tokens_max)

	# Persist assistant turn and increment turn_count
	assistant_text = assistant_obj.get("text") if isinstance(assistant_obj, dict) else str(assistant_obj)
	with get_session() as db:
		assistant_turn = Turn(session_id=session.id, role="assistant", content=assistant_text or "")
		db.add(assistant_turn)
		session = db.get(ChatSession, session.id)
		session.turn_count += 1
		db.add(session)
		db.commit()

	# Extract and persist new memories (compute embeddings at write time)
	facts = extract_memories(llm, payload.message, assistant_text or "")
	if facts:
		with get_session() as db:
			existing = db.exec(select(Memory).where(Memory.user_id == payload.user_id)).all()
			existing_plain = set((m.content or "").strip().lower() for m in existing)
			new_facts = [f for f in facts if f.strip().lower() and f.strip().lower() not in existing_plain]
			if new_facts:
				vectors = get_embeddings(new_facts)
				for fact_text, vec in zip(new_facts, vectors):
					m = Memory(user_id=payload.user_id, content=fact_text, importance=0.6, embedding=vector_to_bytes(vec))
					db.add(m)
				db.commit()
				db.refresh(m)
				# Upsert to vector DB once per new memory
				store.upsert(f"mem:{m.id}", vec)
				print(f"New memory: {m.id} - {m.content}")

	# Summarize every n distinct turns
	with get_session() as db:
		fresh_session = db.get(ChatSession, session.id)		
		if fresh_session.turn_count - fresh_session.summary_count >= settings.summarize_every_n_turns:
			updated = maybe_summarize(session.id)
		else:
			updated = False

	return ChatResponse(session_id=session.id, assistant_json=assistant_obj, summary_updated=bool(updated))