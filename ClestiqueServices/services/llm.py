import logging
import time
from typing import Any, Dict
import google.generativeai as genai


class LLMClient:
    def __init__(self, api_key: str | None, model_name: str) -> None:
        self.model_name = model_name
        self.api_key = api_key
        self._model = None
        if api_key:
            try:
                genai.configure(api_key=api_key)
                # Encourage strict JSON output with expected schema
                system_instruction = (
                    "You are a kind, concise health assistant friend. Keep replies short (<= 180 words). "
                    "Offer empathy, actionable suggestions, and ask one clarifying question when helpful. "
                    "Always respond in compact JSON with keys: type, text, actions (array). No extra prose."
                )
                self._model = genai.GenerativeModel(
                    model_name, system_instruction=system_instruction
                )
            except Exception:
                self._model = None

    def generate_json(
        self, prompt: str, max_output_tokens: int = 256
    ) -> Dict[str, Any]:
        logger = logging.getLogger("uvicorn.error")
        if self._model is not None:
            try:
                # Start timing LLM generation
                start_time = time.time()

                # First attempt: request JSON explicitly
                resp = self._model.generate_content(
                    prompt,
                    generation_config={
                        "max_output_tokens": max_output_tokens,
                        "temperature": 0.3,
                        "response_mime_type": "application/json",
                    },
                )
                # Extract text robustly
                txt = ""
                try:
                    txt = (resp.text or "").strip()
                except Exception:
                    pass
                if not txt:
                    try:
                        for cand in getattr(resp, "candidates", []) or []:
                            content = getattr(cand, "content", None)
                            parts = getattr(content, "parts", []) if content else []
                            for p in parts or []:
                                # Prefer text; otherwise stringify the part
                                t = getattr(p, "text", None)
                                if t:
                                    txt = str(t).strip()
                                    break
                                try:
                                    from google.protobuf.json_format import (
                                        MessageToDict,
                                    )  # type: ignore

                                    txt = str(MessageToDict(p))
                                except Exception:
                                    txt = str(p)
                                break
                            if txt:
                                break
                    except Exception:
                        pass
                if txt:
                    try:
                        import json

                        result = json.loads(txt)
                        # Log LLM generation time
                        llm_time = time.time() - start_time
                        print(
                            f"🤖 LLM Generation: {llm_time:.4f}s | Model: {self.model_name}"
                        )
                        return result
                    except Exception:
                        result = {"type": "assistant_reply", "text": txt, "actions": []}
                        # Log LLM generation time
                        llm_time = time.time() - start_time
                        print(
                            f"🤖 LLM Generation: {llm_time:.4f}s | Model: {self.model_name}"
                        )
                        return result
                # Second attempt: do not force JSON, allow plain text
                resp2 = self._model.generate_content(
                    prompt,
                    generation_config={
                        "max_output_tokens": max_output_tokens,
                        "temperature": 0.5,
                    },
                )
                txt2 = ""
                try:
                    txt2 = (resp2.text or "").strip()
                except Exception:
                    pass
                if not txt2:
                    try:
                        for cand in getattr(resp2, "candidates", []) or []:
                            content = getattr(cand, "content", None)
                            parts = getattr(content, "parts", []) if content else []
                            for p in parts or []:
                                t = getattr(p, "text", None)
                                if t:
                                    txt2 = str(t).strip()
                                    break
                            if txt2:
                                break
                    except Exception:
                        pass
                if txt2:
                    result = {"type": "assistant_reply", "text": txt2, "actions": []}
                    # Log LLM generation time
                    llm_time = time.time() - start_time
                    print(
                        f"🤖 LLM Generation: {llm_time:.4f}s | Model: {self.model_name}"
                    )
                    return result
                raise ValueError("Empty response text from Gemini API (after fallback)")
            except Exception as e:
                logger.error("Gemini generation failed: %s", e)
                # Log LLM generation time even on error
                if "start_time" in locals():
                    llm_time = time.time() - start_time
                    print(
                        f"🤖 LLM Generation: {llm_time:.4f}s | Model: {self.model_name} | ERROR"
                    )
        return {
            "type": "assistant_reply",
            "text": "I'm sorry, I couldn't generate a response right now.",
            "actions": [],
        }
