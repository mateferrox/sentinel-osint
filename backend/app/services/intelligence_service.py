from sqlalchemy.ext.asyncio import (AsyncSession)
from app.core.ai_config import (get_ai_settings)
from app.ai.factory import (create_ai_provider)
from app.ai.context_builder import (ContextBuilder)
from app.ai.engine import (IntelligenceEngine)
from app.repositories.analysis_repository import (AnalysisRepository)
from app.repositories.intelligence_repository import (IntelligenceRepository)
from app.models.intelligence import (IntelligenceReport)


class AnalysisNotFoundError(LookupError):
    pass


class IntelligenceService:

    def __init__(self, session: AsyncSession, engine: IntelligenceEngine | None = None):
        self.session = session

        self.analysis_repository = (AnalysisRepository(session))
        self.repository = (IntelligenceRepository(session))

        settings = get_ai_settings()

        self.context_builder = ContextBuilder(
            max_evidences = (settings.ai_max_evidences),
            max_context_chars = (settings.ai_max_context_chars)
        )

        self.engine = (
            engine
            if engine is not None
            else IntelligenceEngine(create_ai_provider())
        )
    
    async def generate_report(self, analysis_id: str) -> IntelligenceReport:
        async with self.session.begin():
            analysis = await (self.analysis_repository.get_by_id(analysis_id))

            if analysis is None:
                raise AnalysisNotFoundError("Analysis not found")
            
            reports = await (self.repository.get_verification_reports(analysis_id))
            context = self.context_builder.build(reports)
        
        report = await self.engine.analyze(analysis_id, context)

        async with self.session.begin():
            await self.repository.create(report, context)
        
        return report