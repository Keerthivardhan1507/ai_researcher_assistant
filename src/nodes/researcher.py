from langchain.chat_models import init_chat_model
from src.tools.source_validator import validate_search_results
from src.state import ResearchMode
from src.tools.source_credibility import assess_source_credibility
import os
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")


llm = init_chat_model(
    model= "openai/gpt-oss-120b",
    model_provider = "groq",
    temperature = 0.0,
    api_key = api_key,
)

def collect_evidence(task: str, mode: ResearchMode, seen_urls: set[str]) -> list[dict]:
    """Choose sources independently for each planned task."""
    passages = []
    if mode in ("pdf", "hybrid", "adaptive"):
        from src.tools.document_search import document_search

        passages = document_search(task)
        print(f"PDF matches: {len(passages)}")

    if mode == "pdf" or (mode == "adaptive" and passages):
        return passages
    if mode not in ("web", "hybrid", "adaptive"):
        raise ValueError(f"Unknown research mode: {mode}")

    # Importing web_search initializes Tavily, so defer it until a web request.
    from src.tools.web_search import web_search
    from src.tools.relevance_filter import filter_relevant_results

    print("Searching Tavily")
    validated = validate_search_results(web_search(task), seen_urls)
    web_results = filter_relevant_results(task, validated)
    print(f"Relevant web results: {len(web_results)}")
    return web_results + passages


def researcher_node(state):
    research_tasks = state["plan"]
    mode = state.get("mode", "hybrid" if state.get("use_pdfs") else "web")
    print(f"Research mode: {mode}")
    findings = []
    sources = []
    seen_urls = set()
    
    for task in research_tasks:
        
        print(f"\nResearching:{task}")
        
        search_results = collect_evidence(task, mode, seen_urls)
        
        if not search_results:
            findings.append(
                f"Task: {task}\nNo relevant evidence was found."
            )
            continue
        
        context = ""
        
        for item in search_results:
            
            source_id = f"S{len(sources) + 1}"
            
            if item["url"] is None:
                credibility = {
                    "score": None,
                    "level": "unrated",
                    "reason": "Local PDF passage",
                }
                location = {"filename": item["filename"], "page": item["page"]}
            else:
                credibility = assess_source_credibility(item["url"])
                location = {}
            
            sources.append({
                "id":source_id,
                "title":item["title"],
                "url":item["url"],
                "similarity_score": item.get("similarity_score", 0.0),
                "credibility_score": credibility["score"],
                "credibility_level": credibility["level"],
                "credibility_reason": credibility["reason"],
                **location,
            })
            print(
            f"Source: {item['title']} | "
            f"Credibility: {credibility['level']} | "
            f"Score: {credibility['score']}"
)
            context += f"""
            Source ID: {source_id},
            Title:{item["title"]},
            Location: {item["url"] or item["title"]},
            Similarity Score: {item.get("similarity_score", 0.0):.4f}
            Credibility: {credibility["level"]}
            Credibility Reason: {credibility["reason"]}
            Content: {item["content"]}
            """
            
        prompt = f"""
    you are an expert ai reasearcher.
    Research task: {task}
    
    Retrieved evidence: {context}
    
    Instructions:
        1. Summarize the relevant information.
        2. Use only information supported by the retrieved content.
        3. Add source IDs such as [S1] to support your statements.
        4. Mention when evidence is insufficient.
        5. Do not invent facts or references.
    """
        response = llm.invoke(prompt)

        findings.append(
        f"Research Task: {task}\n{response.content[:1200]}"
)
    
    return {
        "findings": findings,
        "sources":sources
    }


