from uuid import UUID
from fastapi import (APIRouter, Depends, HTTPException)
from sqlalchemy.ext.asyncio import (AsyncSession)
from sqlalchemy.exc import SQLAlchemyError
from app.db.session import get_db
from app.ai.providers.base import (AIProviderError)
from app.ai.validator import (OutputValidationError)
from app.models.intelligence import (IntelligenceReport)
from app.services.intelligence_service import (IntelligenceService, AnalysisNotFoundError)
from app.repositories.intelligence_repository import (IntelligenceRepository)

router = APIRouter(prefix = "/intelligence", tags = ["AI Intelligence"])

@router.post("/analyses/{analysis_id}", response_model = IntelligenceReport, status_code = 201)
async def generate_intelligence(analysis_id: UUID, db: AsyncSession = Depends(get_db)):
    try:
        service = IntelligenceService(db)

        return await service.generate_report(str(analysis_id))
    except AnalysisNotFoundError as exc:
        raise HTTPException(status_code = 404, detail = "Analysis not found") from exc
    
    except AIProviderError as exc:
        raise HTTPException(status_code = 502, detail = "AI output validation failed") from exc
    
    except SQLAlchemyError as exc:
        raise HTTPException(status_code = 503, detail = "Database unavailable") from exc
    
    except ValueError as exc:
        raise HTTPException(status_code = 422, detail = "Unsupported intelligence context") from exc


@router.get("/reports/{report_id}", response_model = IntelligenceReport)
async def get_intelligence_report(report_id: UUID, db: AsyncSession = Depends(get_db)):
    repository = IntelligenceRepository(db)
    record = await repository.get_by_id(str(report_id))

    if record is None:
        raise HTTPException(status_code = 404, detail = "Intelligence report not found")
    
    return IntelligenceReport.model_validate(record.payload)