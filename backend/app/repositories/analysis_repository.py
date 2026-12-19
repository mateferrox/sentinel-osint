from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.analysis import AnalysisResponse
from app.db.models import (AnalysisRecord, EvidenceRecord, ProfileRecord, VerificationRecord, ProviderRecord)


class AnalysisRepository:

    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, analysis: AnalysisResponse):
        if not analysis.simulated:
            raise ValueError("Only laboratory analyses are supported")

        if any(
            not evidence.simulated
            for evidence in analysis.evidences
        ):
            raise ValueError("Non-laboratory evidence is not supported")
        
        summary = analysis.model_dump(
            mode = "json",
            exclude = {
                "profiles",
                "evidences",
                "providers",
                "verification_reports"
            }
        )

        record = AnalysisRecord(
            id = analysis.search_id,
            status = analysis.status,
            simulated = analysis.simulated,
            summary = summary
        )
        self.session.add(record)

        await self.session.flush()

        for evidence in analysis.evidences:
            self.session.add(
                EvidenceRecord(
                    id = evidence.evidence_id,
                    analysis_id = record.id,
                    content_hash = evidence.content_hash,
                    collected_at = evidence.collected_at,
                    payload = evidence.model_dump(mode = "json")
                )
            )
        
        await self.session.flush()

        for profile in analysis.profiles:
            self.session.add(
                ProfileRecord(
                    analysis_id = record.id,
                    evidence_id = profile.evidence_id,
                    platform = profile.platform.value,
                    payload = profile.model_dump(mode = "json")
                )
            )

        for report in analysis.verification_reports:
            self.session.add(
                VerificationRecord (
                    id = report.verification_id,
                    evidence_id = report.evidence_id,
                    status = report.status.value,
                    quality_score = report.quality_score,
                    payload = report.model_dump(mode = "json")
                )
            )
        
        for provider in analysis.providers:
            self.session.add(
                ProviderRecord(
                    analysis_id = record.id,
                    payload = provider.model_dump(mode = "json")
                )
            )
        
        await self.session.flush()
        return record
    

    async def get_by_id(self, analysis_id: str) -> AnalysisRecord | None:
        statement = select(
            AnalysisRecord
        ).where(
            AnalysisRecord.id == analysis_id,
            AnalysisRecord.simulated.is_(True)
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()


    async def list_recent(self, limit: int = 20, offset: int = 0) -> list[AnalysisRecord]:
        statement = (
            select(AnalysisRecord)
            .where(AnalysisRecord.simulated.is_(True))
            .order_by(AnalysisRecord.created_at.desc(), AnalysisRecord.id.desc())
            .limit(limit)
            .offset(offset)
        )

        result = await self.session.execute(statement)
        return list(result.scalars().all())