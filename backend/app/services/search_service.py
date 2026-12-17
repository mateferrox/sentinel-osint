import logging
import time
from uuid import uuid4
from app.models.search import SearchRequest
from app.models.analysis import AnalysisResponse
from app.core.engine import ProviderEngine
from app.services.normalization_service import (NormalizationService)
from app.services.deduplication_service import (DeduplicationService)
from app.services.evidence_service import (EvidenceService)

logger = logging.getLogger(__name__)

class SearchService:
    
    def __init__(self, engine: ProviderEngine):
        self.engine = engine
        self.normalizer = NormalizationService()
        self.deduplicator = DeduplicationService()
        self.evicence_service = EvidenceService()
    
    async def search(self, request: SearchRequest) -> AnalysisResponse:
        if not request.authorized:
            raise PermissionError("Analysis authorization required")
        
        start = time.perf_counter()

        raw_profiles, reports = (await self.engine.execute(request))
        normalized_profiles = []
        evidences = []
        normalization_errors = 0

        for original in raw_profiles:
            try:
                normalized = (self.normalizer.normalize_profile(original))
                evidence = (self.evicence_service.create_evidence(original, normalized))
                
                normalized = normalized.model_copy(
                    update = {
                        "evidence_id": evidence.evidence_id
                    }
                )

                normalized_profiles.append(normalized)
                evidences.append(evidence)
            
            except ValueError:
                normalization_errors += 1

                logger.warning("Invalid profile data from %s", original.platform.value)
        
        unique_profiles = (
            self.deduplicator.deduplicate(normalized_profiles)
        )

        duplicates_removed = (len(normalized_profiles) - len(unique_profiles))

        completed = sum(report.status == "completed" for report in reports)

        if completed == 0:
            status = "failed"
        
        elif (completed == len(reports) and normalization_errors == 0):
            status = "completed"
        
        else:
            status = "partial"
        
        duration = (time.perf_counter() - start) * 1000
        
        return AnalysisResponse(
            search_id = str(uuid4()),
            status = status,
            simulated = True,
            total_results = len(unique_profiles),
            raw_results = len(raw_profiles),
            duplicates_removed = duplicates_removed,
            normalization_errors = normalization_errors,
            evidence_count = len(evidences),
            profiles = unique_profiles,
            evidences = evidences,
            providers = reports,
            duration_ms = round(duration, 2)
        )