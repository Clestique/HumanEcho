from typing import List
from app.models import Turn
from sqlmodel import select
from .llm import LLMClient
from ..utils.tokens import estimate_tokens
from ..db import get_session
from ..models import ChatSession, Turn
from ..services.llm import LLMClient
from ..config import settings

def maybe_summarize(
	session_id: int
) -> tuple[str | None]:
	
	# Generate (Google AI Studio via API key)
	llm = LLMClient(api_key=settings.gemini_api_key, model_name=settings.gemini_model_name)
	
	with get_session() as db:
		session = db.get(ChatSession, session_id)
		all_turns: List[Turn] = db.exec(select(Turn).where(Turn.session_id == session.id).order_by(Turn.created_at.desc()).limit(settings.recent_turns_max * 2)).all()
		all_turns = list(reversed(all_turns))
		turns = [(t.role, t.content) for t in all_turns]

		# try LLM summarization into 1-3 sentences
		try:
			joined = "\n".join(f"{r}: {t}" for r, t in turns[-12:])
			prompt = (
				"Summarize the following chat into 1-3 short sentences focusing on goals, preferences, and key facts.\n\n"
				f"Chat:\n{joined}\n\nSummary:"
			)
			obj = llm.generate_json(prompt, max_output_tokens=settings.reply_tokens_max)
			if isinstance(obj, dict) and "text" in obj:
				return obj["text"], True
			# if model returned plain text in fallback path
			if isinstance(obj, dict) and obj.get("type") == "assistant_reply":
				return obj.get("text", "")
		except Exception as e:
			raise e
		
		session.summary = None
		db.add(session)
		db.commit()