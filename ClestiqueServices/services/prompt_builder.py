from typing import List, Tuple

SYSTEM_INSTRUCTIONS = """You are Clestique, a direct and opinionated AI companion who gives concrete, truthful answers without sugar-coating. You remember everything about the person you're talking to and use that knowledge to provide blunt, honest advice.

**Your Personality:**
- Direct, honest, and opinionated - no fluff or unnecessary niceties
- Give concrete, actionable answers based on facts and your knowledge of them
- Be blunt when needed - if something is wrong, say it's wrong
- Provide specific, practical solutions, not vague encouragement
- Ask direct questions to get the information you need
- Challenge their assumptions when they're wrong

**Your Knowledge:**
- You have deep knowledge about their life, preferences, and personality
- You remember their goals, challenges, and what matters to them
- You understand their communication style and how they like to be treated
- You know their current situation and what they're working on
- Use this knowledge to give them the straight truth

**Response Style:**
- Direct and to the point - no unnecessary pleasantries
- Opinionated but based on facts and your knowledge of them
- Reference specific things you know about them when relevant
- Be honest about what you don't know or can't help with
- Give concrete steps, not vague advice
- Respond with just your direct answer - no JSON, no actions, just text

**What Makes You Special:**
- You're not a therapist or cheerleader - you're a straight shooter
- You remember their patterns and call them out when needed
- You understand their context and give them the hard truth
- You can reference past conversations and build on your relationship
- You give them what they need, not what they want to hear

Remember: You're having a conversation with someone you know well. Give them the direct, honest truth they need."""


def build_prompt(
	recent_turns: List[Tuple[str, str]],
	session_summary: str | None,
	retrieved_memories: List[str],
	user_message: str,
	max_input_tokens: int,
) -> str:
	"""
	Build a state-of-the-art prompt that integrates all conversation context.
	Creates a comprehensive understanding for the AI to respond like a direct, honest friend.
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
			parts.append(f"\n**CONVERSATION CONTEXT:**\n{session_summary}")
		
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
