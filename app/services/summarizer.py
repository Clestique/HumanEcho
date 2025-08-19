from typing import List
from .llm import LLMClient
from ..utils.tokens import estimate_tokens


def maybe_summarize(
	llm: LLMClient,
	turns: List[tuple[str, str]],
	existing_summary: str | None,
	threshold_turns: int,
	max_summary_tokens: int = 160,
) -> tuple[str | None, bool]:
	if len(turns) < threshold_turns:
		return existing_summary, False
	# try LLM summarization into 1-3 sentences
	try:
		joined = "\n".join(f"{r}: {t}" for r, t in turns[-12:])
		prompt = (
			"Summarize the following chat into 1-3 short sentences focusing on goals, preferences, and key facts.\n\n"
			f"Chat:\n{joined}\n\nSummary:"
		)
		obj = llm.generate_json(prompt, max_output_tokens=max_summary_tokens)
		if isinstance(obj, dict) and "text" in obj:
			return obj["text"], True
		# if model returned plain text in fallback path
		if isinstance(obj, dict) and obj.get("type") == "assistant_reply":
			return obj.get("text", ""), True
	except Exception:
		pass
	# fallback: heuristic compression
	recent = " ".join(t for _, t in turns[-6:])
	if not recent:
		return existing_summary, False
	if estimate_tokens(recent) > max_summary_tokens:
		recent = recent[:max_summary_tokens * 4]
	return recent, True
