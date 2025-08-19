def estimate_tokens(text: str) -> int:
	# Approximate: 1 token ~ 4 chars in English
	return max(1, len(text) // 4)
