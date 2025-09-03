from typing import List
from sqlmodel import select
from db import get_session
from models import ChatSession, Turn
from services.llm import generate
from config import settings

def maybe_summarize(
	session_id: int
) -> bool:
	"""
	Create or update a human-like conversation context summary.
	Like a real friend who remembers what we've been talking about and where we left off.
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
		previous_summary = session.summary if session.summary else "This is a new conversation."

		print(f"Previous context: {previous_summary}")
		
		try:			
			# Create a human-like conversation context prompt
			prompt = (
				"You are a close friend who's been having a conversation with someone. You need to update your understanding of what you've been talking about and where the conversation is now.\n\n"
				
				"WHAT YOU REMEMBER SO FAR:\n"
				f"{previous_summary}\n\n"
				
				"RECENT CONVERSATION:\n"
				f"{turns}\n\n"
				
				"TASK: Update your understanding of the conversation like a real friend would. Write 2-3 sentences that capture:\n\n"
				
				"**What we're talking about right now** - The current topic, issue, or situation\n"
				"**How they're feeling** - Their mood, concerns, excitement, or state of mind\n"
				"**What's important to them** - Their priorities, goals, or what they're focused on\n"
				"**Where we are in the conversation** - Are we just starting, in the middle of something, or wrapping up?\n\n"
				
				"Write it naturally, like you're thinking to yourself about your friend:\n"
				"- Use natural language, not formal summaries\n"
				"- Include emotional context and personal details\n"
				"- Mention specific things they said or how they said them\n"
				"- Keep it conversational and human\n\n"
				
				"EXAMPLE STYLE:\n"
				"- \"We've been talking about their job search - they're feeling frustrated with the process but excited about a new opportunity they found. They're asking for advice on how to prepare for interviews.\"\n"
				"- \"They're planning their vacation to Japan and are super excited but worried about the language barrier. We're going through their itinerary and they want recommendations for places to stay.\"\n"
				"- \"They're having a rough day at work and feeling overwhelmed with deadlines. They're looking for ways to manage stress and stay organized.\"\n\n"
				
				"YOUR UPDATED UNDERSTANDING:"
			)
			
			response = generate(prompt, max_output_tokens=200)

			# Handle the response as a simple string
			if response and isinstance(response, str):
				new_summary = response.strip()
				# Skip if no meaningful change or if not enough new turns
				if not new_summary or new_summary == session.summary:
					return False
				if (session.turn_count - (session.summary_count or 0)) < settings.summarize_every_n_turns:
					return False
				# Update the session with the new summary and summary_count
				session.summary = new_summary
				session.summary_count = session.turn_count
				db.add(session)
				db.commit()
				print(f"Context updated: {new_summary}")
				return True
				
		except Exception as e:
			print(f"Context update failed: {e}")
			return False
		
		return False