from datetime import datetime, timezone
from time import perf_counter
from uuid import uuid4
from app.ai.providers.base import (BaseAIProvider)
from app.ai.context_builder import (ContextBuilder, IntelligenceContext)
from app.ai.validator import (IntelligenceOutputValidator)
from app.ai.prompts import PROMPT_VERSION
from app.models.intelligence import (IntelligenceReport)



class IntelligenceEngine:
    
    def __init__(self, provider: BaseAIProvider):
        self.provider = provider
        self.validator = (IntelligenceOutputValidator())

    async def analyze(self, analysis_id: str, context: IntelligenceReport):
        if not context.simulated:
            raise ValueError("Only laboratory contexts are supported")
        
        start = perf_counter()
        context_hash = (ContextBuilder.calculate_hash(context))

        result = await self.provider.generate(context)
        self.validator.validate(result.output, context)
        
        duration_ms = (perf_counter() - start) * 1000

        return IntelligenceReport(
            report_id = str(uuid4()),
            analysis_id = analysis_id,
            provider = result.provider,
            model = result.model,
            prompt_version = PROMPT_VERSION,
            context_hash = context_hash,
            simulated = True,
            requires_human_review = True,
            duration_ms = round(duration_ms, 2),
            usage = result.usage,
            output = result.output,
            created_at = datetime.now(timezone.utc)
        )