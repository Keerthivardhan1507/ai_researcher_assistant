from sklearn.metrics.pairwise import cosine_similarity
from src.tools.embedding_model import generate_embeddings

SIMILARITY_THRESHOLD = 0.40

def filter_relevant_results(research_task,search_results):
    
    
    relavent_results = []
    
    task_embedding = generate_embeddings(research_task)
    
    for item in search_results:
        
        content = item["title"] + " " + item["content"]
        
        content_embedding = generate_embeddings(content)
        
        similarity = cosine_similarity(
            task_embedding.reshape(1,-1),
            content_embedding.reshape(1,-1)
        )[0][0]
        
        similarity = float(similarity)
        
        print(f"\nRelavenvce:{similarity:.4f} | "
              f"Title:{item["title"]}"
            )
        
        if similarity >= SIMILARITY_THRESHOLD:
            item["similarity_score"] = similarity
            relavent_results.append(item)
            
    return relavent_results            
