from typing import List
from sqlmodel import select
from ..db import get_session
from ..models import ChatSession, Turn
from ..services.llm import LLMClient
from ..config import settings

def maybe_summarize(
	session_id: int
) -> bool:
	"""
	Create or update a human-like memory summary of the conversation.
	Incorporates previous summary, handles contradictions, and maintains contextual information.
	Returns True if summarization was successful, False otherwise.
	"""
		
	with get_session() as db:
		session = db.get(ChatSession, session_id)
		if not session:
			print(f"Session {session_id} not found")
			return False
		
		# Get recent conversation turns for context
		all_turns: List[Turn] = db.exec(select(Turn).where(Turn.session_id == session.id).order_by(Turn.created_at.desc()).limit(settings.recent_turns_max * 2)).all()
		all_turns = list(reversed(all_turns))
		turns = [(t.role, t.content) for t in all_turns]
		
		# Get previous summary if it exists
		previous_summary = session.summary if session.summary else "No previous context available."

		print(f"Previous summary: {previous_summary}")
		
		try:			
			# Create a comprehensive memory update prompt
			prompt = (
				"You are creating or updating a human-like memory of an new or ongoing conversation. Your task is to create or update "
				"the contextual understanding of the user and their interaction with the app.\n\n"
				
				"PREVIOUS MEMORY CONTEXT:\n"
				f"{previous_summary}\n\n"
				
				"RECENT CONVERSATION:\n"
				f"{turns}\n\n"
				
				"INSTRUCTIONS:\n"
				"1. ANALYZE the recent conversation for new information, contradictions, or clarifications\n"
				"2. INTEGRATE new information with existing memory, updating or correcting previous understanding\n"
				"3. IDENTIFY if the user:\n"
				"   - Confirms, denies, or contradicts previous assumptions\n"
				"   - Provides new goals, preferences, or concerns\n"
				"   - Shows emotional state changes or satisfaction levels\n"
				"   - Validates or rejects app suggestions\n"
				"4. MAINTAIN important contextual details that help understand the user's needs\n"
				"5. CREATE a coherent, updated memory summary (2-4 sentences)\n\n"
				
				"FOCUS ON:\n"
				"- User's evolving goals and preferences\n"
				"- Emotional tone and satisfaction with app responses\n"
				"- Any corrections or clarifications to previous understanding\n"
				"- Key facts, constraints, or requirements mentioned\n"
				"- User's agreement/disagreement with app suggestions\n\n"
				
				"UPDATED MEMORY SUMMARY:"
			)
			
			llm = LLMClient(api_key=settings.gemini_api_key, model_name=settings.gemini_model_name)
			obj = llm.generate_json(prompt, max_output_tokens=settings.reply_tokens_max)

			# If the response is a dictionary and contains a "text" key, update the session summary
			if isinstance(obj, dict) and "text" in obj:
				new_summary = obj["text"]
				# Update the session with the new summary and summary_count
				session.summary = new_summary
				session.summary_count = session.turn_count  # Mark all current turns as summarized
				db.add(session)
				db.commit()
				print(f"Summary updated. Turn count: {session.turn_count}, Summary count: {session.summary_count}")
				return True
				
			# Fallback for plain text response
			if isinstance(obj, dict) and obj.get("type") == "assistant_reply":
				new_summary = obj.get("text", "")
				if new_summary:
					session.summary = new_summary
					session.summary_count = session.turn_count  # Mark all current turns as summarized
					db.add(session)
					db.commit()
					print(f"Summary updated (fallback). Turn count: {session.turn_count}, Summary count: {session.summary_count}")
					return True
					
		except Exception as e:
			# If summarization fails, keep the previous summary
			print(f"Summarization failed: {e}")
			return False
		
		# If all else fails, return False
		return False