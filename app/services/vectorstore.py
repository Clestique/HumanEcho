from typing import List, Tuple
from math import sqrt


def cosine_similarity(a: list[float], b: list[float]) -> float:
	dot = sum(x * y for x, y in zip(a, b))
	na = sqrt(sum(x * x for x in a)) or 1.0
	nb = sqrt(sum(y * y for y in b)) or 1.0
	return dot / (na * nb)


class LocalVectorStore:
	def __init__(self) -> None:
		self._items: list[tuple[str, list[float]]] = []  # (id, vector)

	def upsert(self, item_id: str, vector: list[float]) -> None:
		for i, (iid, _) in enumerate(self._items):
			if iid == item_id:
				self._items[i] = (item_id, vector)
				return
		self._items.append((item_id, vector))

	def search(self, query: list[float], top_k: int = 5, min_sim: float = 0.0) -> List[Tuple[str, float]]:
		scores = [(iid, cosine_similarity(vec, query)) for iid, vec in self._items]
		scores.sort(key=lambda x: x[1], reverse=True)
		return [(iid, s) for iid, s in scores[:top_k] if s >= min_sim]


store = LocalVectorStore()
