from src.tools.embedding_model import generate_embeddings
from sklearn.metrics.pairwise import cosine_similarity

research_task = "Challenges in solar panel efficiency and energy storage"

sentences = [
    "Solar panel efficiency can be improved through advanced photovoltaic materials.",
    "Battery storage systems face challenges related to cost and degradation.",
    "The history of cricket and its popularity around the world."
]

task_embedding = generate_embeddings(research_task)

for sentence in sentences:
    embeddings = generate_embeddings(sentence)
    
    
    similarity  = cosine_similarity(
        task_embedding.reshape(1,-1),
        embeddings.reshape(1,-1)
    )[0][0]
    
    print("\nsentence",sentence)
    print("Similarity Score:",round(float(similarity),4))

