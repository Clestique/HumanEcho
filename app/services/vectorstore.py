from typing import List, Tuple, Optional, Iterable
from math import sqrt

try:
	from qdrant_client import QdrantClient
	from qdrant_client.http.models import Distance, VectorParams, PointStruct
	_has_qdrant = True
except Exception:
	# Keep optional; only required if vector_backend == "qdrant"
	QdrantClient = None  # type: ignore
	Distance = None  # type: ignore
	VectorParams = None  # type: ignore
	PointStruct = None  # type: ignore
	_has_qdrant = False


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


class QdrantVectorStore:
	def __init__(self, url: str, api_key: Optional[str], collection: str, dim: int) -> None:
		if not _has_qdrant:
			raise RuntimeError("qdrant-client is not installed")
		self.collection = collection
		self.client = QdrantClient(url=url, api_key=api_key)
		self._ensure_collection(dim)

	def _ensure_collection(self, dim: int) -> None:
		try:
			self.client.get_collection(self.collection)
		except Exception:
			self.client.recreate_collection(
				collection_name=self.collection,
				vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
			)

	def upsert(self, item_id: str, vector: list[float]) -> None:
		# Use numeric point id when possible; also store original id in payload
		point_id: int | str
		try:
			if item_id.startswith("mem:"):
				point_id = int(item_id.split(":", 1)[1])
			else:
				point_id = item_id
		except Exception:
			point_id = item_id
		self.client.upsert(
			collection_name=self.collection,
			points=[PointStruct(id=point_id, vector=vector, payload={"iid": item_id})],
		)

	def search(self, query: list[float], top_k: int = 5, min_sim: float = 0.0) -> List[Tuple[str, float]]:
		results = self.client.search(
			collection_name=self.collection,
			query_vector=query,
			limit=top_k,
			score_threshold=min_sim if min_sim > 0 else None,
		)
		pairs: List[Tuple[str, float]] = []
		for r in results:
			orig = None
			try:
				orig = (r.payload or {}).get("iid")  # type: ignore
			except Exception:
				orig = None
			if isinstance(orig, str):
				pairs.append((orig, float(r.score)))
			else:
				pairs.append((f"mem:{r.id}", float(r.score)))
		return pairs


def backfill_vectors(pairs: Iterable[tuple[str, list[float]]]) -> None:
	"""Efficiently upsert many id->vector pairs into the global store.

	For the local store this is a simple loop; for Qdrant we could batch in the future.
	"""
	for iid, vec in pairs:
		store.upsert(iid, vec)


# Global store instance; initialized on startup
store: LocalVectorStore | QdrantVectorStore = LocalVectorStore()


def init_vectorstore(settings) -> None:
	"""Initialize global vector store based on settings.

	Expected settings fields:
	- vector_backend: "local" | "qdrant"
	- vector_dim: int
	- qdrant_url: Optional[str]
	- qdrant_api_key: Optional[str]
	- qdrant_collection: str
	"""
	global store
	backend = getattr(settings, "vector_backend", "local").lower()
	if backend == "qdrant":
		url = getattr(settings, "qdrant_url", None)
		api_key = getattr(settings, "qdrant_api_key", None)
		collection = getattr(settings, "qdrant_collection", "memories")
		dim = int(getattr(settings, "vector_dim", 384))
		if not url:
			raise RuntimeError("Qdrant backend selected but qdrant_url is not set")
		store = QdrantVectorStore(url=url, api_key=api_key, collection=collection, dim=dim)
	else:
		store = LocalVectorStore()
