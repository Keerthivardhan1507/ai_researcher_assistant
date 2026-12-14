from src.rag.ingestion import get_chroma_collection
from src.tools.embedding_model import generate_embeddings


def retrieve_passages(query: str, limit: int = 3, minimum_similarity: float = 0.40):
    """Return relevant indexed passages in cosine similarity order."""
    if limit <= 0:
        return []

    collection = get_chroma_collection()
    result_count = min(limit, collection.count())
    if result_count == 0:
        return []

    results = collection.query(
        query_embeddings=[generate_embeddings(query).tolist()],
        n_results=result_count,
        include=["documents", "metadatas", "distances"],
    )
    return [
        {
            "content": document,
            "filename": metadata["source"],
            "page": metadata["page"],
            "similarity_score": 1.0 - distance,
        }
        for document, metadata, distance in zip(
            results["documents"][0], results["metadatas"][0], results["distances"][0]
        )
        if 1.0 - distance >= minimum_similarity
    ]
