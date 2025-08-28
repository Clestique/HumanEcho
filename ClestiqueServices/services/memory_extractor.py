from typing import List
from .llm import LLMClient
import json


def extract_memories(llm: LLMClient, user_text: str) -> List[str]:
    prompt = f"""
    You are a **memory-extraction** assistant for an AI companion that remembers everything about the user like a close human friend would.

    **Input:** `{user_text}`

    **Task:** Extract **anything and everything** the user reveals about themselves that a close friend would remember. Think like a human friend who stores every detail about their friend's life, personality, and preferences.

    **Extract these categories (like a human friend would remember):**

    **Personal Identity:**
    - Name, age, location, job, education, family members
    - Physical appearance, style preferences, how they present themselves
    - Personality traits, communication style, sense of humor
    - Cultural background, languages spoken, where they grew up

    **Life Context:**
    - Living situation (roommates, alone, with family)
    - Daily routines, work schedule, commute details
    - Financial situation, budget constraints, spending habits
    - Life stage, relationship status, dating preferences
    - Recent life changes, upcoming events, plans

    **Preferences & Tastes:**
    - Food likes/dislikes, favorite restaurants, cooking habits
    - Music, movies, books, entertainment preferences
    - Hobbies, interests, activities they enjoy or want to try
    - Style preferences (clothing, home decor, aesthetic)
    - Communication preferences (text vs call, response timing)

    **Goals & Aspirations:**
    - Career goals, personal goals, bucket list items
    - Health/fitness goals, learning objectives
    - Travel plans, life milestones they're working toward
    - Skills they want to develop, things they want to learn

    **Health & Wellness:**
    - Medical conditions, medications, allergies
    - Sleep patterns, stress triggers, energy levels
    - Exercise habits, fitness level, physical limitations
    - Mental health, mood patterns, coping mechanisms

    **Relationships & Social:**
    - How they like to be treated, pet peeves, boundaries
    - Social preferences, introvert/extrovert tendencies
    - Relationship dynamics they prefer, communication needs
    - Past experiences that shaped them, trauma or positive memories

    **Quirks & Unique Traits:**
    - Habits, routines, superstitions, rituals
    - Fears, anxieties, things that make them happy
    - Unique skills, talents, or knowledge areas
    - Funny stories, embarrassing moments, achievements

    **Rules:**
    1. **Output format:** Only a JSON array of strings. Example: `["Name: Sarah", "Lives alone in downtown apartment", "Prefers text over phone calls", "Loves spicy food but can't handle it", "Always wears black", "Training for first marathon", "Hates being interrupted when working"]`
    2. **Be comprehensive:** Extract everything a friend would remember, not just health data
    3. **Include context:** Capture preferences, opinions, and personality traits
    4. **Normalize data:**
       - Dates → ISO format when specific, keep vague phrases
       - Numbers → Use digits: `2 kids`, `age 32`
       - Names → Include when mentioned: `Name: John`, `Friend: Maria`
    5. **Style:** Each item ≤ 80 characters, concise but descriptive
    6. **Prioritize:** Order by what's most important for relationship building
    7. **Limit:** Return up to 20 items, or `[]` if none found
    8. **No extra text:** Output only the JSON array

    **Examples of good extractions:**
    - "I'm Sarah, I live alone and I'm training for my first marathon" → `["Name: Sarah", "Lives alone", "Training for first marathon"]`
    - "I hate when people interrupt me while I'm working" → `["Hates being interrupted when working"]`
    - "I'm a night owl and I love spicy food but my stomach can't handle it" → `["Night owl", "Loves spicy food but can't handle it"]`
    - "I'm trying to learn Spanish and I want to visit Spain next year" → `["Learning Spanish", "Wants to visit Spain next year"]`
    - "I'm pretty introverted and I prefer texting over phone calls" → `["Introverted", "Prefers text over phone calls"]`
    - "I work as a graphic designer and I'm really into minimalist design" → `["Graphic designer", "Loves minimalist design"]`
    - "I have anxiety about public speaking but I'm working on it" → `["Anxiety about public speaking", "Working on public speaking"]`
"""

    try:
        response = llm.generate_json(prompt, max_output_tokens=200)

        # Handle the LLM response format
        if isinstance(response, dict) and "text" in response:
                text_content = response["text"]
            # Try to parse JSON array from the text
                    if "[" in text_content and "]" in text_content:
                        start = text_content.find("[")
                        end = text_content.rfind("]") + 1
                        if start >= 0 and end > start:
                            json_str = text_content[start:end]
                            memories = json.loads(json_str)
                            if isinstance(memories, list):
                        return [
                            mem
                            for mem in memories
                            if isinstance(mem, str) and mem.strip()
                        ]

        # If response is already a list
        elif isinstance(response, list):
            return [mem for mem in response if isinstance(mem, str) and mem.strip()]

        print("Memory extraction failed: Unexpected response format")
        return []

    except Exception as e:
        print(f"Memory extraction failed: {e}")
        return []
