from pydantic import Field
from app.models.search import SearchResponse
from app.models.evidence import Evidence


class AnalysisResponse(SearchResponse):
    raw_results: int = 0
    duplicates_removed: int = 0
    normalization_errors: int = 0
    evidence_count: int = 0
    evidences: list[Evidence] = Field(default_factory = list)