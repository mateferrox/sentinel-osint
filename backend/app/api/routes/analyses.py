from uuid import UUID
from fastapi import (APIRouter, Depends, HTTPException, Query)
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.db.models import AnalysisRecord
from app.repositories.analysis_repository import (AnalysisRepository)
from app.models.history import (AnalysisHistoryItem, AnalysisHistoryResponse)


router = APIRouter(prefix = "/analyses", tags = ["Analyses"])


def to_history_item(record: AnalysisRecord) -> AnalysisHistoryItem:
    return AnalysisHistoryItem(
        analysis_id = record.id,
        status = record.status,
        simulated = record.simulated,
        created_at = record.created_at,
        total_results = record.summary.get("total_results", 0),
        evidence_count = record.summary.get("evidence_count", 0),
        average_quality_score = record.summary.get("average_quality_score")
    )


@router.get("/", response_model = AnalysisHistoryResponse)
async def list_analyses(
    limit: int = Query(default = 20, ge = 1, le = 100),
    offset: int = Query(default = 0, ge = 0),
    db: AsyncSession = Depends(get_db)
):
    repository = AnalysisRepository(db)
    records = await repository.list_recent(limit = limit, offset = offset)
    items = [
        to_history_item(record)
        for record in records
    ]

    return AnalysisHistoryResponse(
        items = items,
        limit = limit,
        offset = offset,
        count = len(items)
    )


@router.get("/{analysis_id}", response_model = AnalysisHistoryItem)
async def get_analysis(analysis_id: UUID, db: AsyncSession = Depends(get_db)):
    repository = AnalysisRepository(db)

    record = await repository.get_by_id(str(analysis_id))
    if record is None:
        raise HTTPException(status_code = 404, detail = "Analysis not found")
    
    return to_history_item(record)