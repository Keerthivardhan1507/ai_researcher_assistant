from src.tools.embedding_model import generate_embeddings

text = "Solar energy improves renewable electricity generation."

result = generate_embeddings(text)

print(result.shape)
print(result[:10])

