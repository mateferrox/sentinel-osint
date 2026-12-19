from datetime import datetime
from pydantic import BaseModel


class AnalysisHistoryItem(BaseModel):
    analysis_id: str
    status: str
    simulated: bool
    created_at: datetime
    total_results: int
    evidence_count: int
    average_quality_score: float | None = None


class AnalysisHistoryResponse(BaseModel):
    items: list[AnalysisHistoryItem]
    limit: int
    offset: int
    count: int