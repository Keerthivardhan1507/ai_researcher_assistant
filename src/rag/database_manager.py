from collections import Counter

from src.rag.ingestion import get_chroma_collection


def get_database_stats() -> dict:
    """Count indexed documents, distinct source pages and chunks."""
    collection = get_chroma_collection()
    total_chunks = collection.count()
    metadata = collection.get(include=["metadatas"])["metadatas"] if total_chunks else []
    documents = {item["source"] for item in metadata}
    pages = {(item["source"], item["page"]) for item in metadata}
    return {
        "collection_name": collection.name,
        "total_documents": len(documents),
        "total_pages": len(pages),
        "total_chunks": total_chunks,
        "status": "Ready" if total_chunks else "Empty",
    }


def list_documents() -> list[dict]:
    """List indexed filenames and their chunk counts."""
    collection = get_chroma_collection()
    metadata = collection.get(include=["metadatas"])["metadatas"]
    counts = Counter(item["source"] for item in metadata)
    return [
        {"filename": filename, "total_chunks": count}
        for filename, count in sorted(counts.items())
    ]


def inspect_chunks(filename: str | None = None, limit: int = 5) -> list[dict]:
    """Return stored passages, optionally filtered by exact filename."""
    if limit <= 0:
        raise ValueError("Limit must be greater than zero.")

    collection = get_chroma_collection()
    results = collection.get(
        where={"source": filename} if filename else None,
        limit=limit,
        include=["documents", "metadatas"],
    )
    return [
        {
            "id": chunk_id,
            "filename": metadata["source"],
            "page": metadata["page"],
            "chunk_index": metadata["chunk_index"],
            "word_count": len(document.split()),
            "content": document,
        }
        for chunk_id, document, metadata in zip(
            results["ids"], results["documents"], results["metadatas"]
        )
    ]
