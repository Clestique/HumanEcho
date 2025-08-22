from typing import List, Optional
from ..config import settings
import google.generativeai as genai
import numpy as np


_st_model = None
_gemini_embed_model = None
_use_gemini = False


def _ensure_embed_backend() -> None:
	global _st_model, _gemini_embed_model, _use_gemini
	if _st_model is not None or _gemini_embed_model is not None:
		return
	# Prefer Gemini embeddings if API key is set
	if getattr(settings, "gemini_api_key", None):
		try:
			genai.configure(api_key=settings.gemini_api_key)
			_gemini_embed_model = settings.gemini_embed_model
			_use_gemini = True
			return
		except Exception:
			pass
	# Sentence-transformers backend
	try:
		from sentence_transformers import SentenceTransformer
		_st_model = SentenceTransformer("all-MiniLM-L6-v2")
	except Exception:
		_st_model = None


def get_embeddings(texts: List[str]) -> List[List[float]]:
	_ensure_embed_backend()
	if _use_gemini and _gemini_embed_model is not None:
		try:
			# google-generativeai currently expects single content per call; loop for list inputs
			vectors: List[List[float]] = []
			for t in texts:
				resp = genai.embed_content(model=_gemini_embed_model, content=t)
				vectors.append((resp.get("embedding") or {}).get("values", []))
			return vectors
		except Exception:
			pass
	if _st_model is not None:
		vecs = _st_model.encode(texts, normalize_embeddings=True).tolist()
		return vecs
	# very weak fallback: bag-of-chars hashing to 256 dims
	dim = 256
	vectors: List[List[float]] = []
	for t in texts:
		acc = [0.0] * dim
		for ch in t:
			acc[ord(ch) % dim] += 1.0
		# L2 normalize
		norm = sum(v * v for v in acc) ** 0.5 or 1.0
		vectors.append([v / norm for v in acc])
	return vectors


def vector_to_bytes(vector: List[float]) -> bytes:
	"""Serialize a vector to bytes (float32) for compact DB storage."""
	arr = np.asarray(vector, dtype=np.float32)
	return arr.tobytes()


def bytes_to_vector(blob: Optional[bytes]) -> List[float]:
	"""Deserialize bytes (float32) back to a Python list of floats."""
	if not blob:
		return []
	arr = np.frombuffer(blob, dtype=np.float32)
	return arr.tolist()
