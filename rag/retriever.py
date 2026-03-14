# rag/retriever.py

from sentence_transformers import SentenceTransformer
from utils.database import get_supabase

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

def retrieve_relevant_chunks(
    query: str,
    machine_id: str,
    top_k: int = 5,
    threshold: float = 0.4
) -> list[dict]:
    """
    Query ke liye relevant manual chunks dhundo
    vector similarity se.
    """
    supabase = get_supabase()

    # Query ka embedding banao
    query_embedding = embedding_model.encode(query).tolist()

    # Supabase vector search
    result = supabase.rpc("match_manual_chunks", {
        "query_embedding": query_embedding,
        "match_machine_id": machine_id,
        "match_threshold": threshold,
        "match_count": top_k
    }).execute()

    return result.data or []