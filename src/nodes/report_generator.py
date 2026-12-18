from langchain.chat_models import init_chat_model
import os
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
llm = init_chat_model(
    model= "openai/gpt-oss-120b",
    model_provider = "groq",
    api_key = api_key,
    temperature = 0.0,
)

def report_generator_node(state):
    question = state["question"]
    findings  = state["findings"]
    sources = state["sources"]
    if not sources:
        return {"final_report": "No relevant evidence was found in the selected sources."}
    
    
    source_references = [
        {
            "id": source["id"],
            "title": source["title"],
            "location": source["url"] or source["title"],
        }
        for source in sources
    ]
        
    
    prompt = f"""
    you are a professional research report writer.
    Research Question: {question}
    Research Findings: {findings}
    Available sources: {source_references}
    Create a concise research report containing:
    
    1. Introduction
    2. Key Findings
    3. Detailed Analysis
    4. Advantages and Limitations
    5. Conclusion

    Use clear headings and professional language.
    Cite supporting source IDs inline. After the conclusion, list cited sources
    with their URLs or PDF filenames and page numbers.
    Do not invent facts or citations.
    """
    
    print("Number of findings:", len(findings))
    print("Total finding characters:",
      sum(len(x) for x in findings))
    print("Number of sources:", len(source_references))
    
    response = llm.invoke(prompt)
    return {"final_report": response.content}

    
