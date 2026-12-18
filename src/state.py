from typing import Literal, NotRequired, TypedDict

ResearchMode = Literal["web", "pdf", "hybrid", "adaptive"]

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
    mode: NotRequired[ResearchMode]
    use_pdfs: NotRequired[bool]
