from typing import List
from .llm import LLMClient


def extract_memories(llm: LLMClient, user_text: str, assistant_text: str) -> List[str]:
    """
    Extract meaningful memories from a conversation turn using LLM.

    Returns a list of concise, factual statements about the user's preferences,
    background, goals, or important information that should be remembered.
    """

    prompt = f"""You are a memory extraction system. Your job is to identify and extract meaningful, factual information about the user that should be remembered for future conversations.

    Analyze this conversation turn and extract 1-3 concise, factual statements about the user. Focus on:
    - Personal preferences (likes, dislikes, preferences)
    - Background information (job, location, family, etc.)
	- Goals or intentions
	- Important facts or constraints
	- Behavioral patterns or habits

	User: {user_text}
	Assistant: {assistant_text}

	Extract only factual, verifiable information. Avoid opinions, temporary states, or vague statements.
	Format each memory as a clear, concise sentence starting with "The user" or "User".

	Return a JSON array of strings, each containing one memory statement. If no meaningful memories are found, return an empty array [].

	Example output:
	["The user prefers vegetarian food", "The user works as a software engineer", "The user lives in Boston"]

	Memories:"""

    try:
        response = llm.generate_json(prompt, max_output_tokens=200)

        # Handle different response formats
        if isinstance(response, dict):
            # If LLM returns structured JSON
            if "memories" in response:
                memories = response["memories"]
            elif "text" in response:
                memories = response["text"]
            else:
                # Try to parse as array directly
                memories = response.get("result", [])
        elif isinstance(response, list):
            memories = response
        else:
            # Fallback: try to extract from text response
            text = str(response)
            if "[" in text and "]" in text:
                # Try to extract JSON array from text
                start = text.find("[")
                end = text.rfind("]") + 1
                if start >= 0 and end > start:
                    try:
                        import json

                        memories = json.loads(text[start:end])
                    except:
                        memories = []
            else:
                memories = []

        # Validate and clean memories
        if not isinstance(memories, list):
            memories = []

        cleaned_memories = []
        for memory in memories:
            if isinstance(memory, str) and memory.strip():
                # Clean up the memory text
                cleaned = memory.strip()
                if len(cleaned) > 10 and len(cleaned) < 200:  # Reasonable length
                    cleaned_memories.append(cleaned)

        return cleaned_memories[:3]  # Limit to 3 memories

    except Exception as e:
        # Fallback to basic heuristic if LLM fails
        print(f"Memory extraction failed: {e}")
        return _fallback_extraction(user_text, assistant_text)


def _fallback_extraction(user_text: str, assistant_text: str) -> List[str]:
    """Fallback extraction using basic heuristics when LLM fails."""
    candidates = []

    # Look for common patterns that indicate personal information
    text = (user_text + " " + assistant_text).lower()

    patterns = [
        "i like",
        "i love",
        "i prefer",
        "i enjoy",
        "i work",
        "i am a",
        "i'm a",
        "my job",
        "i live",
        "i'm from",
        "i am from",
        "my goal",
        "i want to",
        "i need to",
        "i usually",
        "i always",
        "i never",
        "my name",
        "i'm called",
        "i am called",
    ]

    for pattern in patterns:
        if pattern in text:
            # Find the sentence containing this pattern
            sentences = (user_text + " " + assistant_text).split(".")
            for sent in sentences:
                if pattern in sent.lower() and len(sent.strip()) > 10:
                    candidates.append(sent.strip())
                    break

    return candidates[:2]  # Return at most 2 from fallback
