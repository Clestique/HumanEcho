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

        # Handle the LLM response format
        if isinstance(response, dict):
            # Check if the response has the expected LLM format
            if "text" in response:
                # The LLM returned its standard format, try to parse the text as JSON
                text_content = response["text"]
                try:
                    import json
                    # Try to find JSON array in the text
                    if "[" in text_content and "]" in text_content:
                        start = text_content.find("[")
                        end = text_content.rfind("]") + 1
                        if start >= 0 and end > start:
                            json_str = text_content[start:end]
                            memories = json.loads(json_str)
                            if isinstance(memories, list):
                                return _clean_memories(memories)
                except Exception:
                    pass
                
                # If JSON parsing fails, try to extract sentences from the text
                sentences = text_content.split(".")
                memories = []
                for sentence in sentences:
                    sentence = sentence.strip()
                    if sentence and len(sentence) > 10 and len(sentence) < 200:
                        # Check if it looks like a memory statement
                        if any(keyword in sentence.lower() for keyword in ["user", "prefers", "likes", "works", "lives", "wants", "needs"]):
                            memories.append(sentence)
                return _clean_memories(memories[:3])
            else:
                # Try to parse as array directly
                memories = response.get("result", [])
                if isinstance(memories, list):
                    return _clean_memories(memories)
        elif isinstance(response, list):
            return _clean_memories(response)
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
                        if isinstance(memories, list):
                            return _clean_memories(memories)
                    except Exception:
                        pass

        # If all else fails, use fallback extraction
        return _fallback_extraction(user_text, assistant_text)

    except Exception as e:
        # Fallback to basic heuristic if LLM fails
        print(f"Memory extraction failed: {e}")
        return _fallback_extraction(user_text, assistant_text)


def _clean_memories(memories: List[str]) -> List[str]:
    """Clean and validate memory strings."""
    cleaned_memories = []
    for memory in memories:
        if isinstance(memory, str) and memory.strip():
            # Clean up the memory text
            cleaned = memory.strip()
            # Remove quotes if present
            if cleaned.startswith('"') and cleaned.endswith('"'):
                cleaned = cleaned[1:-1]
            if len(cleaned) > 10 and len(cleaned) < 200:  # Reasonable length
                cleaned_memories.append(cleaned)
    
    return cleaned_memories[:3]  # Limit to 3 memories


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
