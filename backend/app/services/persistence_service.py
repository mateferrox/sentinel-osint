from sqlalchemy.ext.asyncio import AsyncSession
from app.models.analysis import AnalysisResponse
from app.repositories.analysis_repository import (AnalysisRepository)



class PersistenceService:
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = AnalysisRepository(session)

    
    async def save_analysis(self, analysis: AnalysisResponse) -> str:
        async with self.session.begin():
            record = await self.repository.create(analysis)
            analysis_id = record.id

            return analysis_id