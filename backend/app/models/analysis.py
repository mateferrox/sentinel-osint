from pydantic import Field
from app.models.search import SearchResponse
from app.models.evidence import Evidence
from app.models.verification import (VerificationReport)


class AnalysisResponse(SearchResponse):
    raw_results: int = 0
    duplicates_removed: int = 0
    normalization_errors: int = 0
    evidence_count: int = 0
    evidences: list[Evidence] = Field(default_factory = list)
    verification_reports: list[VerificationReport] = Field(default_factory = list)
    valid_evidences: int = 0
    invalid_evidences: int = 0
    review_required: int = 0
    average_quality_score: float | None = None