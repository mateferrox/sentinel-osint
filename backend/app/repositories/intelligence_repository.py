from sqlalchemy import select
from sqlalchemy.ext.asyncio import (AsyncSession)
from app.db.models import (IntelligenceRecord, VerificationRecord, EvidenceRecord)
from app.models.intelligence import (IntelligenceReport)
from app.ai.context_builder import (IntelligenceContext)



class IntelligenceRepository:

    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_verification_reports(self, analysis_id: str) -> list[dict]:
        statement = (
            select(VerificationRecord)
            .join(EvidenceRecord, VerificationRecord.evidence_id == EvidenceRecord.id)
            .where(EvidenceRecord.analysis_id == analysis_id)
            .order_by(EvidenceRecord.id, VerificationRecord.id)
        )

        result = await self.session.execute(statement)
        records = result.scalars().all()

        return [
            record.payload
            for record in records
        ]

    async def create(self, report: IntelligenceReport, context: IntelligenceContext) -> IntelligenceRecord:
        record = IntelligenceRecord(
            id = report.report_id,
            analysis_id = report.analysis_id,
            provider = report.provider,
            model = report.model,
            prompt_version = report.prompt_version,
            content_hash = report.context_hash,
            simulated = report.simulated,
            payload = report.model_dump(mode = "json"),
            context = context.model_dump(mode = "json"),
            created_at = report.created_at
        )
        self.session.add(record)

        await self.session.flush()
        return record

    async def get_by_id(self, report_id: str) -> IntelligenceRecord | None:
        statement = select(IntelligenceRecord).where(IntelligenceRecord.id == report_id, IntelligenceRecord.simulated.is_(True))
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()