from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from app.ai.providers.base import AIProviderError
from app.ai.validator import OutputValidationError
from app.api.routes.analyses import to_history_item
from app.api.routes.graph import GraphResponse, get_graph
from app.api.routes.search import get_search_service
from app.db.models import AnalysisRecord, IntelligenceRecord
from app.db.session import get_db
from app.models.analysis import AnalysisResponse
from app.models.history import AnalysisHistoryItem, AnalysisHistoryResponse
from app.models.intelligence import IntelligenceReport
from app.models.search import SearchRequest
from app.repositories.analysis_repository import AnalysisRepository
from app.security.access import Principal, analyst, audit, current_user, require_owner
from app.security.limits import analysis_limit, ai_limit
from app.security.models import AnalysisOwner
from app.services.intelligence_service import IntelligenceService, AnalysisNotFoundError
from app.services.search_service import SearchService

router = APIRouter(tags=["Protected laboratory"])


@router.post("/search/", response_model = AnalysisResponse)
async def search_profiles(
    request: SearchRequest,
    user: Principal = Depends(analyst),
    service: SearchService = Depends(get_search_service),
    db: AsyncSession = Depends(get_db),
):
    analysis_limit.check(user.user_id)
    try:
        # Keep the synthetic provider configuration from lessons 02–08.
        result = await service.search(request)
        async with db.begin():
            await AnalysisRepository(db).create(result)
            db.add(AnalysisOwner(analysis_id=result.search_id, user_id=user.user_id))
            audit(db, user.user_id, "analysis_created", result.search_id)
        return result
    except PermissionError as exc:
        raise HTTPException(403, "Analysis authorization required") from exc
    except SQLAlchemyError as exc:
        raise HTTPException(503, "Persistence unavailable") from exc
    except ValueError as exc:
        raise HTTPException(422, "Unsupported analysis") from exc


@router.get("/analyses/", response_model=AnalysisHistoryResponse)
async def list_analyses(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: Principal = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    async with db.begin():
        records = (await db.scalars(
            select(AnalysisRecord).join(AnalysisOwner)
            .where(AnalysisOwner.user_id == user.user_id, AnalysisRecord.simulated.is_(True))
            .order_by(AnalysisRecord.created_at.desc(), AnalysisRecord.id.desc())
            .limit(limit).offset(offset)
        )).all()
        items = [to_history_item(r) for r in records]
        return AnalysisHistoryResponse(items = items, limit = limit, offset = offset, count = len(items))


@router.get("/analyses/{analysis_id}", response_model = AnalysisHistoryItem)
async def read_analysis(
    analysis_id: UUID, user: Principal = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    aid = str(analysis_id)
    async with db.begin():
        await require_owner(db, aid, user)
        record = await AnalysisRepository(db).get_by_id(aid)
        if record is None:
            raise HTTPException(404, "Analysis not found")
        
        item = to_history_item(record)
        audit(db, user.user_id, "analysis_read", aid)
        return item


@router.get("/graph/{analysis_id}", response_model = GraphResponse)
async def read_graph(
    analysis_id: UUID, user: Principal = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    async with db.begin():
        await require_owner(db, str(analysis_id), user)
        graph = await get_graph(analysis_id, db)
        audit(db, user.user_id, "graph_read", str(analysis_id))
        return graph


@router.post("/intelligence/analyses/{analysis_id}", response_model = IntelligenceReport, status_code=201)
async def generate_report(
    analysis_id: UUID, user: Principal = Depends(analyst),
    db: AsyncSession = Depends(get_db),
):
    aid = str(analysis_id)
    async with db.begin():
        await require_owner(db, aid, user)
        ai_limit.check(user.user_id)
        audit(db, user.user_id, "ai_requested", aid)

    # IntelligenceService manages separate read/write transactions.
    try:
        report = await IntelligenceService(db).generate_report(aid)
    except AnalysisNotFoundError as exc:
        raise HTTPException(404, "Analysis not found") from exc
    except (AIProviderError, OutputValidationError) as exc:
        raise HTTPException(502, "AI provider or output error") from exc
    except SQLAlchemyError as exc:
        raise HTTPException(503, "Database unavailable") from exc
    except ValueError as exc:
        raise HTTPException(422, "Unsupported intelligence context") from exc
    async with db.begin():
        audit(db, user.user_id, "ai_completed", report.report_id)
    return report


@router.get("/intelligence/reports/{report_id}", response_model = IntelligenceReport)
async def read_report(
    report_id: UUID, user: Principal = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    async with db.begin():
        record = await db.scalar(select(IntelligenceRecord).join(
            AnalysisOwner, IntelligenceRecord.analysis_id == AnalysisOwner.analysis_id
        ).where(IntelligenceRecord.id == str(report_id), IntelligenceRecord.simulated.is_(True), AnalysisOwner.user_id == user.user_id))
        if record is None:
            raise HTTPException(404, "Report not found")
        
        report = IntelligenceReport.model_validate(record.payload)
        audit(db, user.user_id, "report_read", str(report_id))
        return report