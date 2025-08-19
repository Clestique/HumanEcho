import os
from typing import Any, Dict


class LLMClient:
	def __init__(self, use_vertex: bool, model_name: str, project: str | None, location: str) -> None:
		self.use_vertex = use_vertex and bool(project)
		self.model_name = model_name
		self.project = project
		self.location = location
		self._vertex_model = None
		if self.use_vertex:
			try:
				import vertexai
				from vertexai.generative_models import GenerativeModel
				vertexai.init(project=project, location=location)
				self._vertex_model = GenerativeModel(model_name)
			except Exception:
				self.use_vertex = False

	def generate_json(self, prompt: str, max_output_tokens: int = 256) -> Dict[str, Any]:
		if self.use_vertex and self._vertex_model is not None:
			try:
				from vertexai.generative_models import GenerationConfig
				cfg = GenerationConfig(temperature=0.3, max_output_tokens=max_output_tokens)
				resp = self._vertex_model.generate_content([prompt], generation_config=cfg)
				txt = resp.text or "{}"
				import json
				return json.loads(txt)
			except Exception:
				pass
		# fallback: trivial JSON echo for local testing
		return {
			"type": "assistant_reply",
			"text": "Thanks for sharing. Here is a friendly, brief response based on your message.",
			"actions": [],
		}
