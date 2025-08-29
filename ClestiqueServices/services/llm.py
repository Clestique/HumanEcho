import logging
import time
import requests


class LLMClient:
    def __init__(self, api_key: str | None, model_name: str = "grok-4") -> None:
        self.model_name = model_name
        self.api_key = api_key
        self.base_url = "https://api.x.ai/v1"
        
    def generate_json(
        self, prompt: str, max_output_tokens: int = 256
    ) -> str:
        """Generate a simple text response (legacy method name kept for compatibility)"""
        return self.generate(prompt, max_output_tokens)

    def generate(self, prompt: str, max_output_tokens: int = 200) -> str:
        """Generate a simple text response"""
        logger = logging.getLogger("uvicorn.error")
        if not self.api_key:
            return "I'm sorry, I couldn't generate a response right now."
            
        try:
            # Start timing LLM generation
            start_time = time.time()

            # Prepare the request for Grok 4
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": max_output_tokens,
                "temperature": 0.3
            }

            # Make the API call to Grok 4
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                
                # Log LLM generation time
                llm_time = time.time() - start_time
                print(f"🤖 LLM Generation: {llm_time:.4f}s | Model: {self.model_name}")
                return content
            else:
                logger.error(f"Grok API error: {response.status_code} - {response.text}")
                raise Exception(f"Grok API error: {response.status_code}")
                
        except Exception as e:
            logger.error("Grok generation failed: %s", e)
            # Log LLM generation time even on error
            if "start_time" in locals():
                llm_time = time.time() - start_time
                print(f"🤖 LLM Generation: {llm_time:.4f}s | Model: {self.model_name} | ERROR")
                
        return "I'm sorry, I couldn't generate a response right now."
