from typing import List, Tuple
# from ..utils.tokens import estimate_tokens

SYSTEM_INSTRUCTIONS = (
	"You are a kind, concise health assistant friend. \n"
	"- Keep replies short (<= 180 words).\n"
	"- Offer empathy, actionable suggestions, and ask one clarifying question when helpful.\n"
	"- Respond in JSON with keys: type, text, actions (array).\n"
)


def build_prompt(
	recent_turns: List[Tuple[str, str]],
	session_summary: str | None,
	retrieved_memories: List[str],
	user_message: str,
	max_input_tokens: int,
) -> str:
	parts: List[str] = [SYSTEM_INSTRUCTIONS]
	if session_summary:
		parts.append(f"Session summary: {session_summary}\n")
	if retrieved_memories:
		parts.append("Relevant user memories:\n" + "\n".join(f"- {m}" for m in retrieved_memories) + "\n")
	parts.append("Recent conversation (most recent last):\n")
	for role, text in recent_turns[-8:]:
		parts.append(f"{role}: {text}")
	parts.append(f"user: {user_message}\nassistant:")

	prompt = "\n".join(parts)
	# truncate if needed
	# while estimate_tokens(prompt) > max_input_tokens and len(recent_turns) > 0:
	# 	recent_turns = recent_turns[1:]
	# 	parts = [SYSTEM_INSTRUCTIONS]
	# 	if session_summary:
	# 		parts.append(f"Session summary: {session_summary}\n")
	# 	if retrieved_memories:
	# 		parts.append("Relevant user memories:\n" + "\n".join(f"- {m}" for m in retrieved_memories) + "\n")
	# 	parts.append("Recent conversation (most recent last):\n")
	# 	for role, text in recent_turns[-8:]:
	# 		parts.append(f"{role}: {text}")
	# 	parts.append(f"user: {user_message}\nassistant:")
	# 	prompt = "\n".join(parts)
	return prompt
