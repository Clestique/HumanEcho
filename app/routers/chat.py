from fastapi import APIRouter, HTTPException
from sqlmodel import select
from typing import List
from ..schemas import ChatRequest, ChatResponse
from ..db import get_session
from ..models import ChatSession, Turn
from ..services.prompt_builder import build_prompt
from ..services.llm import LLMClient
from ..services.summarizer import maybe_summarize
from ..services.memory_extractor import extract_memories
from ..config import settings
from sqlalchemy.orm import Session
from ..services.embeddings import generate_embeddings
from ..services.vectorstore import engine
from ..services.vectorstore import Memory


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
	# with get_session() as db:
	# 	mems: List[Memory] = db.exec(select(Memory).where(Memory.user_id == payload.user_id)).all()
	# 	query_vec = get_embeddings([payload.message])[0]
	# 	retrieved = store.search(query_vec, top_k=settings.vector_top_k, min_sim=settings.vector_min_sim)
	# 	# Optional nucleus/top-p filtering over similarity scores
	# 	if settings.vector_top_p < 1.0 and retrieved:
	# 		total = sum(max(s, 0.0) for _, s in retrieved)
	# 		if total > 0:
	# 			acc = 0.0
	# 			trimmed = []
	# 			for iid, s in retrieved:
	# 				acc += max(s, 0.0)
	# 				trimmed.append((iid, s))
	# 				if acc / total >= settings.vector_top_p:
	# 					break
	# 			retrieved = trimmed
	# 	retrieved_texts = []
	# 	retrieved_ids = set()
	# 	for iid, _score in retrieved:
	# 		try:
	# 			mid = int(iid.split(":")[1])
	# 			retrieved_ids.add(mid)
	# 		except Exception:
	# 			continue
	# 	for m in mems:
	# 		if m.id in retrieved_ids:
	# 			retrieved_texts.append(m.content)
	
	query_embedding = generate_embeddings(payload.message)
	with Session(engine) as db_session:
		print('- List All Memories and Their Distances to the Query:')
		for doc, distance in db_session.query(
			Memory,
			Memory.content_vec.cosine_distance(query_embedding).label('distance')
		).all():
			print(f'  - distance: {distance}\n'
				f'    content: {doc.content}')

		print('- The Most Relevant Memory and Its Distance to the Query:')
		result = db_session.query(
			Memory,
			Memory.content_vec.cosine_distance(query_embedding).label('distance')
		).order_by(
			'distance'
		).limit(1).first()
		
		if result is not None:
			doc, distance = result
			print(f'  - distance: {distance}\n'
				f'    content: {doc.content}')
		else:
			print('  - No memories found in database')

		# Add top and similarity threshold parameters
		top_k = 5  # Number of top memories to retrieve
		similarity_threshold = 0.6  # Minimum similarity threshold (1 - distance)
		
		# Retrieve memories with top_k and similarity threshold
		retrieved_memories = []
		relevant_docs = db_session.query(
			Memory,
			Memory.content_vec.cosine_distance(query_embedding).label('distance')
		).order_by(
			'distance'
		).limit(top_k).all()
		
		for doc, distance in relevant_docs:
			similarity = 1 - distance  # Convert distance to similarity
			if similarity >= similarity_threshold:
				retrieved_memories.append(doc.content)
				print(f'  - Retrieved memory (similarity: {similarity:.3f}): {doc.content}')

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
	facts = extract_memories(llm, payload.message, assistant_text or "")
	data = []
	for text in facts:
		# Generate the embedding for the text via Jina AI API.
		embedding = generate_embeddings(text)
		data.append({
			'text': text,
			'embedding': embedding,
			'user_id': payload.user_id,
			'importance': 0.6,  # Default importance for extracted memories
			'type': 'extracted'  # Type for memories extracted from conversation
		})

	with Session(engine) as db_session:
		print('- Inserting Data to TiDB...')
		for item in data:
			print(f'  - Inserting: {item["text"]}')
			db_session.add(Memory(
				user_id=item['user_id'],
				content=item['text'],
				content_vec=item['embedding'],
				importance=item['importance'],
				type=item['type']
			))
		db_session.commit()

	# Summarize every n distinct turns
	with get_session() as db:
		fresh_session = db.get(ChatSession, session.id)		
		if fresh_session.turn_count - fresh_session.summary_count >= settings.summarize_every_n_turns:
			updated = maybe_summarize(session.id)
		else:
			updated = False

	return ChatResponse(session_id=session.id, assistant_json=assistant_obj, summary_updated=bool(updated))