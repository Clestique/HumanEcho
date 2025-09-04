from fastapi import APIRouter, HTTPException
from typing import List
from services.vectorstore import list_all_memories, search_memories as qdrant_search_memories, add_memory, delete_all_memories_for_user
from services.embeddings import generate_embeddings
import uuid

router = APIRouter()


@router.get("/")
def list_memories(user_id: str) -> List[dict]:
    """
    Get all memories from Qdrant for a specific user.
    user_id is required to filter memories by user.
    """
    try:
        # Get all memories for the user from Qdrant
        memories = list_all_memories(user_id)
        
        out = []
        for i, (content) in enumerate(memories):
            out.append({
                "id": f"memory_{i}_{user_id}",  # Generate a simple ID since Qdrant uses UUIDs
                "user_id": user_id,
                "text": content
            })
        
        return out
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve memories: {str(e)}")


@router.get("/{memory_id}")
def get_memory(memory_id: str, user_id: str) -> dict:
    """
    Get a specific memory by ID from Qdrant.
    Note: Since Qdrant uses UUIDs, this endpoint provides limited functionality.
    user_id is required to ensure the user can only access their own memories.
    """
    try:
        # Get all memories for the user and find the one with matching ID
        memories = list_all_memories(user_id)
        
        # Try to find memory by ID (this is a simplified approach)
        for i, (content) in enumerate(memories):
            if f"memory_{i}_{user_id}" == memory_id:
                return {
                    "id": memory_id,
                    "user_id": user_id,
                    "text": content
                }
        
        raise HTTPException(status_code=404, detail="Memory not found or access denied")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve memory: {str(e)}")


@router.delete("/{memory_id}")
def delete_memory(memory_id: str, user_id: str) -> dict:
    """
    Delete a specific memory by ID from Qdrant.
    Note: This is a simplified implementation since Qdrant uses UUIDs.
    user_id is required to ensure the user can only delete their own memories.
    """
    try:
        # Support special-case: delete all via /{memory_id}?user_id=... when memory_id == "all"
        if memory_id == "all":
            deleted_count = delete_all_memories_for_user(user_id)
            return {"message": "Deleted all memories for user", "user_id": user_id, "deleted": deleted_count}

        # For individual deletions, IDs are not tracked 1:1 with Qdrant UUIDs.
        # Keeping existing behavior until a mapping is implemented.
        return {"message": f"Memory deletion is not fully implemented for Qdrant. Memory {memory_id} would be deleted."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete memory: {str(e)}")

# Working
@router.delete("/all/{user_id}")
def delete_all_memories(user_id: str) -> dict:
    """
    Delete all memories for a specific user from Qdrant.
    """
    try:
        deleted_count = delete_all_memories_for_user(user_id)
        return {"message": "Deleted all memories for user", "user_id": user_id, "deleted": deleted_count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete all memories: {str(e)}")


@router.delete("/all")
def delete_all_memories_qp(user_id: str) -> dict:
    """
    Delete all memories for a specific user using query param: /v1/memories/all?user_id=...
    """
    try:
        deleted_count = delete_all_memories_for_user(user_id)
        return {"message": "Deleted all memories for user", "user_id": user_id, "deleted": deleted_count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete all memories: {str(e)}")


@router.post("/")
def create_memory(user_id: str, text: str) -> dict:
    """
    Create a new memory with user_id and text in Qdrant.
    """
    try:
        # Generate embedding for the text
        embedding = generate_embeddings(text)
        
        # Add memory to Qdrant
        add_memory(
            user_id=user_id,
            content=text,
            embedding=embedding
        )
        
        return {
            "id": f"memory_{uuid.uuid4()}_{user_id}",
            "user_id": user_id,
            "text": text,
            "message": "Memory created successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create memory: {str(e)}")


@router.get("/search/{query}")
def search_memories(query: str, user_id: str, top_k: int = 5, similarity_threshold: float = 0.6) -> List[dict]:
    """
    Search memories by similarity to a query text for a specific user using Qdrant.
    user_id is required to ensure the user can only search their own memories.
    """
    try:
        # Generate query embedding
        query_embedding = generate_embeddings(query)
        
        # Search for similar memories using Qdrant
        memory_results = qdrant_search_memories(
            query_embedding=query_embedding,
            user_id=user_id,
            top_k=top_k,
            similarity_threshold=similarity_threshold
        )
        
        out = []
        for i, (content, similarity) in enumerate(memory_results):
            out.append({
                "id": f"memory_{i}_{user_id}",
                "user_id": user_id,
                "text": content,
                "similarity": round(similarity, 3),
                "distance": round(1 - similarity, 3)
            })
        
        return out
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to search memories: {str(e)}")


@router.get("/stats/{user_id}")
def get_memory_stats(user_id: str) -> dict:
    """
    Get memory statistics for a specific user.
    """
    try:
        # Get all memories for the user
        memories = list_all_memories(user_id)
        
        # Calculate statistics
        total_memories = len(memories)
        avg_importance = sum(importance for _, importance in memories) / total_memories if total_memories > 0 else 0
        
        return {
            "user_id": user_id,
            "total_memories": total_memories,
            "average_importance": round(avg_importance, 3),
            "memory_types": {
                "extracted": len([m for m in memories if "extracted" in str(m)]),
                "manual": len([m for m in memories if "manual" in str(m)])
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get memory stats: {str(e)}")