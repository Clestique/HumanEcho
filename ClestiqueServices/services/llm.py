from config import settings
from typing import Optional


def _generate_with_openai(prompt: str, max_output_tokens: int) -> Optional[str]:
    try:
        from openai import OpenAI
        if not settings.openai_api_key:
            return None
        client = OpenAI(api_key=settings.openai_api_key)
        chat = client.chat.completions.create(
            model=settings.openai_model_name,
            messages=[{"role": "assistant", "content": prompt}],
            max_completion_tokens=max_output_tokens,
        )
        return chat.choices[0].message.content
    except Exception as e:
        print(f"OpenAI chat generation failed: {e}")
        return None


def _stream_with_openai(prompt: str, max_output_tokens: int):
    try:
        from openai import OpenAI
        if not settings.openai_api_key:
            return
        client = OpenAI(api_key=settings.openai_api_key)
        stream = client.chat.completions.create(
            model=settings.openai_model_name,
            messages=[{"role": "assistant", "content": prompt}],
            max_completion_tokens=max_output_tokens,
            stream=True,
        )
        for chunk in stream:
            try:
                # OpenAI chat streaming typically places deltas here
                content = None
                choice = chunk.choices[0] if getattr(chunk, "choices", None) else None
                if choice is not None:
                    delta = getattr(choice, "delta", None)
                    if delta is not None:
                        content = getattr(delta, "content", None)
                    # Some SDK variants may expose token directly on message
                    if content is None:
                        message = getattr(choice, "message", None)
                        if message is not None:
                            content = getattr(message, "content", None)
                if content:
                    yield content
            except Exception:
                # Ignore malformed chunks and continue streaming
                continue
    except Exception as e:
        print(f"OpenAI chat streaming failed: {e}")
        return


def _generate_with_gemini(prompt: str, max_output_tokens: int) -> Optional[str]:
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=settings.google_api_key)
        response = client.models.generate_content(
            model=settings.gemini_model_name or "gemini-2.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                safetySettings=[
                    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_CIVIC_INTEGRITY", threshold="BLOCK_NONE"),
                ],
                temperature=settings.temperature,
                topP=settings.top_p,
                maxOutputTokens=max_output_tokens,
            ),
        )
        return response.text
    except Exception as e:
        print(f"Gemini generation failed: {e}")
        return None


def generate(prompt: str, max_output_tokens: int) -> str:
    # Prefer OpenAI GPT-5.1-mini if available
    text = _generate_with_openai(prompt, max_output_tokens)
    # if isinstance(text, str) and text:
    return text

    # # Fallback to Gemini
    # text = _generate_with_gemini(prompt, max_output_tokens)
    # if isinstance(text, str) and text:
    #     return text

    return ""  # Ensure callers receive a string


def stream_generate(prompt: str, max_output_tokens: int):
    """Yield model tokens as they are generated.

    Currently streams via OpenAI if configured.
    """
    # Prefer OpenAI stream when possible
    yield from _stream_with_openai(prompt, max_output_tokens) or []