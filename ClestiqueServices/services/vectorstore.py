from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, PayloadSchemaType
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
        search_result = qdrant_client.search(
            collection_name=MEMORY_COLLECTION,
            query_vector=query_embedding,
            query_filter={"must": [{"key": "user_id", "match": {"value": user_id}}]},
            limit=top_k,
            score_threshold=similarity_threshold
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
        scroll_result = qdrant_client.scroll(
            collection_name=MEMORY_COLLECTION,
            query_filter={"must": [{"key": "user_id", "match": {"value": user_id}}]},
            limit=1000  # Adjust as needed
        )
        
        memories = []
        for point in scroll_result[0]:
            content = point.payload.get("content", "")
            memories.append((content))
            
        return memories
        
    except Exception as e:
        print(f"Error listing memories: {e}")
        return []

# Initialize collection on module import
initialize_collection()