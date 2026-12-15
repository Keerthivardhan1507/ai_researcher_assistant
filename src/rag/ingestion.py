from pathlib import Path
from pypdf import PdfReader
import chromadb

DEFAULT_PERSIST_DIR = "data/chromadb"
DEFAULT_COLLECTION_NAME = "research_pdfs"

def get_chroma_collection(
    persist_dir:str = DEFAULT_PERSIST_DIR,
    collection_name:str = DEFAULT_COLLECTION_NAME
):
    """Open or Create a Persistent ChromDB Collection using cosine distance"""
    client = chromadb.PersistentClient(path = persist_dir)
    collection = client.get_or_create_collection(
        name = collection_name,
        metadata={"hnsw:space":"cosine"},
    )
    return collection

def load_pdf_pages(pdf_path:str) -> list[dict]:
    """Extract text page-by-page from a PDF, preserving filename and page number."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"Pdf file not found in.{pdf_path}")
    
    reader = PdfReader(str(path))
    pages = []
    
    for page_num, page in enumerate(reader.pages,start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append({
                "source":path.name,
                "page":page_num,
                "text":text
            })
    return pages

def chunk_pages(
    pages:list[dict],
    chunk_size :int = 150,
    chunk_overlap :int = 30,
) -> list[dict]:
    """Split each page into overlapping word chunks with deterministic IDs."""
    if chunk_size <= 0:
        raise ValueError("Chunk size must be a positive integer")
    if chunk_overlap < 0:
        raise ValueError("Chunk overlap cannot be negative")

    if chunk_overlap >= chunk_size:
        raise ValueError("Chunk size must be greater than the chunk overlap")
    chunks = []
    step = chunk_size - chunk_overlap
    
    for page in pages:
        words = page["text"].split()
        if not words:
            continue
        for chunk_idx,start in enumerate(range(0,len(words),step)):
            end = start + chunk_size
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words)
            
            chunks.append({
                "id": (f"{page['source']}_p{page['page']}_c{chunk_idx}"),
                "content": chunk_text,
                "metadata": {
                    "source": page["source"],
                    "page": page["page"],
                    "chunk_index": chunk_idx,
                    "word_count":len(chunk_words),
                    "start_word":start,
                    "end_word":min(end,len(words))
                },
            })
            
            if end >= len(words):
                break
    return chunks


def ingest_pdfs(
    pdf_paths:list[str],
    persist_dir:str = DEFAULT_PERSIST_DIR,
    collection_name:str = DEFAULT_COLLECTION_NAME,
    chunk_size:int = 150,
    chunk_overlap:int = 30
) -> dict:
    """Extract chunk,embed and upsert pdf into chromadb"""
    all_pages = []
    for pdf_path in pdf_paths:
        all_pages.extend(load_pdf_pages(pdf_path))
        
        
    chunks = chunk_pages(all_pages,chunk_size=chunk_size,chunk_overlap=chunk_overlap)
    if not chunks:
        raise ValueError("No extractable  text found in the provided pdfs")
    
    ids = [chunk["id"] for chunk in chunks]
    documents = [chunk["content"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]
    
    
    from src.tools.embedding_model import generate_embeddings

    embeddings = generate_embeddings(documents).tolist()
    
    collection = get_chroma_collection(
        persist_dir=persist_dir,
        collection_name=collection_name
    )
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )
    return {
        "files_ingested":len(pdf_paths),
        "pages_extracted":len(all_pages),
        "chunks_upserted":len(chunks),
        "total_in_collection":collection.count(),
        "persist_dir":persist_dir,
        "collection_name":collection_name
    }
