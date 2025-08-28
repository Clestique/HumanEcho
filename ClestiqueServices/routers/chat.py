from fastapi import APIRouter, HTTPException
from sqlmodel import select
from typing import List
from schemas import ChatRequest, ChatResponse
from db import get_session
from models import ChatSession, Turn
from services.prompt_builder import build_prompt
from services.llm import LLMClient
from services.summarizer import maybe_summarize
from services.memory_extractor import extract_memories
from config import settings
from services.embeddings import generate_embeddings
from services.vectorstore import search_memories, add_memory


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
			select(Turn).where(Turn.session_id == session.id).order_by(Turn.created_at.desc()).limit((session.turn_count-session.summary_count)/2)
		).all()
		turns = list(reversed(turns))
		recent_pairs = [(t.role, t.content) for t in turns]		
		session_summary = session.summary or "No previous context available."

	
	# Generate query embedding and search for relevant memories
	query_embedding = generate_embeddings(payload.message)
	print('- Searching for relevant memories...')
	memory_results = search_memories(
		query_embedding=query_embedding,
		user_id=payload.user_id,
		top_k=settings.top_k,
		similarity_threshold=settings.min_similarity
	)
	retrieved_memories = []
	for content, similarity in memory_results:
		retrieved_memories.append(content)
		print(f'  - Retrieved memory (similarity: {similarity:.3f}): {content}')
	if not retrieved_memories:
		print('  - No memories met the similarity threshold')


	# Build prompt with budgets
	input_budget = 4096 - settings.reply_tokens_max
	prompt = build_prompt(
		recent_turns=recent_pairs,
		session_summary=session_summary,
		retrieved_memories=retrieved_memories,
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
	facts = extract_memories(llm, payload.message)
	print('- Storing new memories in Qdrant...')
	for text in facts:
		# Generate the embedding for the text using text-embedding-3-large
		embedding = generate_embeddings(text)
		# Store in Qdrant
		add_memory(
			user_id=payload.user_id,
			content=text,
			embedding=embedding
		)


	# Summarize every n distinct turns
	with get_session() as db:
		fresh_session = db.get(ChatSession, session.id)		
		if fresh_session.turn_count - fresh_session.summary_count >= settings.summarize_every_n_turns:
			updated = maybe_summarize(session.id)
		else:
			updated = False

	return ChatResponse(session_id=session.id, assistant_json=assistant_obj, summary_updated=bool(updated))