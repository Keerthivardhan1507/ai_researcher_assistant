from src.rag.retriever import retrieve_passages


def document_search(query: str):
    return [
        {
            **passage,
            "title": f"{passage['filename']} (p. {passage['page']})",
            "url": None,
        }
        for passage in retrieve_passages(query)
    ]
