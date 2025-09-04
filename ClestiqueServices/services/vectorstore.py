from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    PayloadSchemaType,
    Filter,
    FieldCondition,
    MatchValue,
    PointIdsList,
)
from typing import List, Tuple
from config import settings
import uuid

# Qdrant client configuration
QDRANT_URL = settings.qdrant_url
QDRANT_API_KEY = settings.qdrant_api_key
assert QDRANT_API_KEY is not None

# Initialize Qdrant client
qdrant_client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
)

# Collection name for memories
MEMORY_COLLECTION = "database"

def initialize_collection():
    """Initialize the memories collection with HNSW index"""
    try:
        # Check if collection exists
        collections = qdrant_client.get_collections()
        collection_names = [col.name for col in collections.collections]
        
        if MEMORY_COLLECTION not in collection_names:
            # Create collection with HNSW index
            qdrant_client.create_collection(
                collection_name=MEMORY_COLLECTION,
                vectors_config=VectorParams(
                    size=3072,  # text-embedding-3-large dimension
                    distance=Distance.COSINE,
                    hnsw_config={
                        "m": 16,  # Number of connections per layer
                        "ef_construct": 100,  # Size of the dynamic candidate list
                    }
                )
            )
            print(f"Created collection: {MEMORY_COLLECTION}")

        
        # Ensure payload index for user_id exists (required for filtering)
        try:
            qdrant_client.create_payload_index(
                collection_name=MEMORY_COLLECTION,
                field_name="user_id",
                field_schema=PayloadSchemaType.KEYWORD,
            )
        except Exception as e:
            # If index already exists or server returns a conflict, ignore
            msg = str(e).lower()
            if "already exists" in msg or "exists" in msg or "409" in msg:
                pass
            else:
                raise

    except Exception as e:
        print(f"Error initializing collection: {e}")
        raise

def add_memory(user_id: str, content: str, embedding: List[float]):
    """Add a memory to the Qdrant collection"""
    try:
        point = PointStruct(
            id=str(uuid.uuid4()),
            vector=embedding,
            payload={
                "user_id": user_id,
                "content": content
            }
        )
        
        qdrant_client.upsert(
            collection_name=MEMORY_COLLECTION,
            points=[point]
        )
        print(f"Added memory: {content[:50]}...")
        
    except Exception as e:
        print(f"Error adding memory: {e}")
        raise

def search_memories(query_embedding: List[float], user_id: str, top_k: int = 5, similarity_threshold: float = 0.35) -> List[Tuple[str, float]]:
    """
    Search for relevant memories using cosine similarity
    Returns list of (content, similarity_score) tuples
    """
    try:
        user_filter = Filter(must=[FieldCondition(key="user_id", match=MatchValue(value=user_id))])
        try:
            search_result = qdrant_client.search(
                collection_name=MEMORY_COLLECTION,
                query_vector=query_embedding,
                query_filter=user_filter,
                limit=top_k,
                score_threshold=similarity_threshold,
            )
        except Exception as e:
            # Fallback: search without server-side filter, then filter client-side
            print(f"Server-side filter failed for search, falling back. Reason: {e}")
            search_result = qdrant_client.search(
                collection_name=MEMORY_COLLECTION,
                query_vector=query_embedding,
                limit=max(top_k * 5, 10),
                score_threshold=similarity_threshold,
            )
        
        memories = []
        for result in search_result:
            content = result.payload.get("content", "")
            similarity = result.score
            memories.append((content, similarity))
            
        return memories
        
    except Exception as e:
        print(f"Error searching memories: {e}")
        return []

def list_all_memories(user_id: str) -> List[Tuple[str, float]]:
    """List all memories for a user with their importance scores"""
    try:
        user_filter = Filter(must=[FieldCondition(key="user_id", match=MatchValue(value=user_id))])
        try:
            scroll_result = qdrant_client.scroll(
                collection_name=MEMORY_COLLECTION,
                scroll_filter=user_filter,
                limit=1000,  # Adjust as needed
            )
            points = scroll_result[0]
        except Exception as e:
            # Fallback: scroll without server-side filter, then filter client-side
            print(f"Server-side filter failed for scroll, falling back. Reason: {e}")
            scroll_result = qdrant_client.scroll(
                collection_name=MEMORY_COLLECTION,
                limit=1000,
            )
            points = [p for p in scroll_result[0] if p.payload.get("user_id") == user_id]
        
        memories = []
        for point in points:
            content = point.payload.get("content", "")
            memories.append((content))
            
        return memories
        
    except Exception as e:
        print(f"Error listing memories: {e}")
        return []


def delete_all_memories_for_user(user_id: str) -> int:
    """Delete all memories for a given user. Returns number of deleted points (best-effort)."""
    try:
        # Collect point IDs for the user via server-side filter when possible
        user_filter = Filter(must=[FieldCondition(key="user_id", match=MatchValue(value=user_id))])
        try:
            scroll_result = qdrant_client.scroll(
                collection_name=MEMORY_COLLECTION,
                scroll_filter=user_filter,
                limit=1000,
            )
            points = scroll_result[0]
        except Exception as e:
            print(f"Server-side filter failed for collecting IDs, falling back. Reason: {e}")
            scroll_result = qdrant_client.scroll(
                collection_name=MEMORY_COLLECTION,
                limit=1000,
            )
            points = [p for p in scroll_result[0] if p.payload.get("user_id") == user_id]

        point_ids = [p.id for p in points]
        if not point_ids:
            return 0

        # Attempt typed deletion first
        try:
            qdrant_client.delete(
                collection_name=MEMORY_COLLECTION,
                points_selector=PointIdsList(points=point_ids),
            )
        except Exception as e1:
            # Fallback to dict-shaped selector for broader compatibility
            try:
                qdrant_client.delete(
                    collection_name=MEMORY_COLLECTION,
                    points_selector={"points": point_ids},
                )
            except Exception as e2:
                print(f"Error deleting memories (typed): {e1}; (fallback): {e2}")
                raise

        return len(point_ids)
    except Exception as e:
        print(f"Error deleting all memories for user {user_id}: {e}")
        raise

# Initialize collection on module import
initialize_collection()