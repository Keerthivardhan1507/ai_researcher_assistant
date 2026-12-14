from typing import NotRequired, TypedDict

class Source(TypedDict):
    id:str
    title:str
    url: str | None
    filename: NotRequired[str]
    page: NotRequired[int]
    similarity_score: float
    credibility_score: float | None
    credibility_level: str
    credibility_reason: str

class ResearchState(TypedDict):
    question:str
    plan:list[str]
    findings:list[str]
    sources: list[Source]
    final_report:str
    use_pdfs: NotRequired[bool]
