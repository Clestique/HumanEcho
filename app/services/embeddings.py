from typing import List

try:
	from sentence_transformers import SentenceTransformer
	_model = SentenceTransformer("all-MiniLM-L6-v2")
	extractor = "st"
except Exception:
	_model = None
	extractor = "hash"


def get_embeddings(texts: List[str]) -> List[List[float]]:
	if _model is not None:
		vecs = _model.encode(texts, normalize_embeddings=True).tolist()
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
