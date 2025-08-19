from typing import List
from .llm import LLMClient


def extract_memories(llm: LLMClient, user_text: str, assistant_text: str) -> List[str]:
	# Heuristic: look for sentences with "I [do|like|prefer|am]" or explicit facts.
	candidates: List[str] = []
	for sent in (user_text + " " + assistant_text).split("."):
		st = sent.strip()
		if not st:
			continue
		low = st.lower()
		if "i like" in low or "i prefer" in low or "my goal" in low or "i am" in low or "i usually" in low:
			candidates.append(st)
	# In production, call LLM to classify/clean
	return candidates[:3]
