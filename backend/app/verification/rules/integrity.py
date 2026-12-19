from app.models.evidence import Evidence
from app.models.verification import (RuleResult, RuleStatus, Severity)
from app.verification.base import (BaseVerificationRule)
from app.services.evidence_service import (EvidenceService)

class IntegrityRule(BaseVerificationRule):

    @property
    def rule_id(self) -> str:
        return "INT-001"
    
    @property
    def rule_name(self) -> str:
        return "Evidence Integrity Check"
    
    def evaluate(self, evidence: Evidence) -> RuleResult:
        service = EvidenceService()
        valid = service.verify_integrity(evidence)

        return RuleResult(
            rule_id = self.rule_id,
            rule_name = self.rule_name,
            status = (
                RuleStatus.PASSED
                if valid
                else RuleStatus.FAILED
            ),
            severity = (
                Severity.INFO
                if valid
                else Severity.CRITICAL
            ),

            message = (
                "Evidence hash matches"
                if valid
                else "Evidence integrity mismatch"
            ),
            weight = 4.0
        )