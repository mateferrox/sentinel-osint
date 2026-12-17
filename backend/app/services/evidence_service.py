import hashlib
import json
from typing import Any
from app.models.search import SocialProfile
from app.models.evidence import (Evidence, EvidenceType, EvidenceStatus)


class EvidenceService:

    @staticmethod
    def calculate_hash(data: dict[str, Any]) -> str:
        serialized = json.dumps(
            data,
            sort_keys = True,
            ensure_ascii = False,
            separators = (",", ":"),
            allow_nan = False
        )
        
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


    def create_evidence(self, original: SocialProfile, normalized: SocialProfile) -> Evidence:
        raw_data = original.model_dump(mode = "json")
        normalized_data = normalized.model_dump(mode = "json")
        content_hash = self.calculate_hash(raw_data)

        return Evidence(
            evidence_type = EvidenceType.PROFILE,
            platform = original.platform,
            source = original.source,
            source_url = original.url,
            raw_data = raw_data,
            normalized_data = normalized_data,
            content_hash = content_hash,
            status = EvidenceStatus.UVERIFIED,
            simulated = True
        )
    
    def verify_integrity(self, evidence: Evidence) -> bool:
        calculated_hash = self.calculate_hash(evidence.raw_data)

        return calculated_hash == evidence.content_hash