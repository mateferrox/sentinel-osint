from app.models.evidence import Evidence
from app.models.verification import (VerificationReport)
from app.verification.engine import (VerificationEngine)
from app.verification.registry import (create_default_rule_registry)


class VerificationService:

    def __init__(self, engine: VerificationEngine | None = None):
        if engine is None:
            registry = (create_default_rule_registry())
            engine = VerificationEngine(registry)
        
        self.engine = engine
    
    def verify_evidence(self, evidence: Evidence) -> VerificationReport:
        return self.engine.evaluate(evidence)
    
    def verify_all(self, evidences: list[Evidence]) -> list[VerificationReport]:
        return [
            self.verify_evidence(evidence)
            for evidence in evidences
        ]