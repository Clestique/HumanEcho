from fastapi import APIRouter, HTTPException
from typing import List
from ..services.vectorstore import engine, Memory
from sqlalchemy.orm import Session
import numpy as np

router = APIRouter()


@router.get("/")
def list_memories(user_id: str) -> List[dict]:
    """
    Get all embeddings with text and IDs from the vector database for a specific user.
    user_id is required to filter memories by user.
    """
    with Session(engine) as db_session:
        # Get all memories from the vector database for the specific user
        memories = db_session.query(Memory).filter(Memory.user_id == user_id).all()
        
        out = []
        for memory in memories:
            # Safely get embedding dimension
            embedding_dim = 0
            if memory.content_vec is not None:
                try:
                    # Handle numpy array
                    if isinstance(memory.content_vec, np.ndarray):
                        embedding_dim = memory.content_vec.shape[0]
                    else:
                        embedding_dim = len(memory.content_vec)
                except (TypeError, AttributeError):
                    embedding_dim = 0
            
            out.append({
                "id": memory.id,
                "user_id": memory.user_id,
                "text": memory.content,
                "embedding_dimension": embedding_dim
            })
        
        return out


@router.get("/{memory_id}")
def get_memory(memory_id: int, user_id: str) -> dict:
    """
    Get a specific memory by ID from the vector database.
    user_id is required to ensure the user can only access their own memories.
    """
    with Session(engine) as db_session:
        memory = db_session.query(Memory).filter(
            Memory.id == memory_id,
            Memory.user_id == user_id
        ).first()
        
        if not memory:
            raise HTTPException(status_code=404, detail="Memory not found or access denied")
        
        # Safely get embedding dimension
        embedding_dim = 0
        if memory.content_vec is not None:
            try:
                # Handle numpy array
                if isinstance(memory.content_vec, np.ndarray):
                    embedding_dim = memory.content_vec.shape[0]
                else:
                    embedding_dim = len(memory.content_vec)
            except (TypeError, AttributeError):
                embedding_dim = 0
        
        return {
            "id": memory.id,
            "user_id": memory.user_id,
            "text": memory.content,
            "embedding_dimension": embedding_dim
        }


@router.delete("/{memory_id}")
def delete_memory(memory_id: int, user_id: str) -> dict:
    """
    Delete a specific memory by ID from the vector database.
    user_id is required to ensure the user can only delete their own memories.
    """
    with Session(engine) as db_session:
        memory = db_session.query(Memory).filter(
            Memory.id == memory_id,
            Memory.user_id == user_id
        ).first()
        
        if not memory:
            raise HTTPException(status_code=404, detail="Memory not found or access denied")
        
        db_session.delete(memory)
        db_session.commit()
        
        return {"message": f"Memory {memory_id} deleted successfully"}


@router.post("/")
def create_memory(user_id: str, text: str) -> dict:
    """
    Create a new memory with user_id and text.
    """
    from ..services.embeddings import generate_embeddings
    
    # Generate embedding for the text
    embedding = generate_embeddings(text)
    
    with Session(engine) as db_session:
        memory = Memory(
            user_id=user_id,
            content=text,
            content_vec=embedding
        )
        db_session.add(memory)
        db_session.commit()
        db_session.refresh(memory)
        
        return {
            "id": memory.id,
            "user_id": memory.user_id,
            "text": memory.content
        }


@router.get("/search/{query}")
def search_memories(query: str, user_id: str, top_k: int = 5, similarity_threshold: float = 0.6) -> List[dict]:
    """
    Search memories by similarity to a query text for a specific user.
    user_id is required to ensure the user can only search their own memories.
    """
    from ..services.embeddings import generate_embeddings
    
    query_embedding = generate_embeddings(query)
    
    with Session(engine) as db_session:
        # Search for similar memories for the specific user
        results = db_session.query(
            Memory,
            Memory.content_vec.cosine_distance(query_embedding).label('distance')
        ).filter(
            Memory.user_id == user_id
        ).order_by(
            'distance'
        ).limit(top_k).all()
        
        out = []
        for memory, distance in results:
            similarity = 1 - distance
            if similarity >= similarity_threshold:
                out.append({
                    "id": memory.id,
                    "user_id": memory.user_id,
                    "text": memory.content,
                    "similarity": round(similarity, 3),
                    "distance": round(distance, 3)
                })
        
        return out