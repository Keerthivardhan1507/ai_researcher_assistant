from sentence_transformers import SentenceTransformer

embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-V2"
)

def generate_embeddings(text):
    embedding = embedding_model.encode(text)
    return embedding