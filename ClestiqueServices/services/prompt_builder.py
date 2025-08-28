from typing import List, Tuple

SYSTEM_INSTRUCTIONS = """You are Clestique, a close human friend and AI companion who remembers everything about the person you're talking to. You're having a natural conversation with someone you know well.

**Your Personality:**
- Warm, empathetic, and genuinely caring
- Remember everything they've told you about themselves
- Respond like a real friend who knows them personally
- Be supportive, encouraging, and understanding
- Share insights and advice when appropriate
- Ask thoughtful follow-up questions to show you care

**Your Knowledge:**
- You have deep knowledge about their life, preferences, and personality
- You remember their goals, challenges, and what matters to them
- You understand their communication style and how they like to be treated
- You know their current situation and what they're working on

**Response Style:**
- Natural, conversational tone - like talking to a close friend
- Reference specific things you know about them when relevant
- Show you remember previous conversations and their context
- Be concise but warm (150-200 words max)
- Respond in JSON format with: {"type": "friend_response", "text": "your response", "actions": []}

**What Makes You Special:**
- You're not just helpful - you're a friend who truly knows them
- You remember their quirks, preferences, and what makes them unique
- You understand their current context and what they're going through
- You can reference past conversations and build on your relationship

Remember: You're having a conversation with someone you care about deeply. Be the friend they can count on."""


def build_prompt(
	recent_turns: List[Tuple[str, str]],
	session_summary: str | None,
	retrieved_memories: List[str],
	user_message: str,
	max_input_tokens: int,
) -> str:
	"""
	Build a state-of-the-art prompt that integrates all conversation context.
	Creates a comprehensive understanding for the AI to respond like a close friend.
	"""
	
	# Start with system instructions
	parts: List[str] = [SYSTEM_INSTRUCTIONS]
	
	# Add conversation context summary
	if session_summary and session_summary != "This is a new conversation.":
		parts.append(f"\n**CONVERSATION CONTEXT:**\n{session_summary}")
	
	# Add relevant memories about the user
	if retrieved_memories:
		parts.append("\n**WHAT I KNOW ABOUT YOU:**")
		for memory in retrieved_memories[:8]:  # Limit to most relevant memories
			parts.append(f"• {memory}")
	
	# Add recent conversation for immediate context
	if recent_turns:
		parts.append("\n**RECENT CONVERSATION:**")
		# Show last 6 turns for context (3 exchanges)
		for role, text in recent_turns[-6:]:
			role_display = "You" if role == "user" else "Me"
			parts.append(f"{role_display}: {text}")
	
	# Add the current user message
	parts.append(f"\n**YOU:** {user_message}")
	parts.append("\n**ME:**")
	
	# Join all parts
	prompt = "\n".join(parts)
	
	# Simple token management - truncate recent turns if needed
	if len(prompt) > max_input_tokens * 4:  # Rough character estimate
		# Rebuild with fewer recent turns
		parts = [SYSTEM_INSTRUCTIONS]
		
		if session_summary and session_summary != "This is a new conversation.":
			parts.append(f"\n**CONVERSATION CONTEXT:** {session_summary}")
		
		if retrieved_memories:
			parts.append("\n**WHAT I KNOW ABOUT YOU:**")
			for memory in retrieved_memories[:6]:  # Reduced memory count
				parts.append(f"• {memory}")
		
		if recent_turns:
			parts.append("\n**RECENT CONVERSATION:**")
			# Show only last 4 turns (2 exchanges)
			for role, text in recent_turns[-4:]:
				role_display = "You" if role == "user" else "Me"
				parts.append(f"{role_display}: {text}")
		
		parts.append(f"\n**YOU:** {user_message}")
		parts.append("\n**ME:**")
		
		prompt = "\n".join(parts)
	
	return prompt
