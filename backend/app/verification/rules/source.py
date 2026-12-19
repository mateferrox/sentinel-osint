from app.models.evidence import Evidence
from app.models.verification import (RuleResult, RuleStatus, Severity, SourceReliability)
from app.verification.base import (BaseVerificationRule)


class SourceClassifier:
    LAB_SOURCES = frozenset({
        "synthetic_lab_dataset"
    })

    @classmethod
    def classify(cls, evidence: Evidence) -> SourceReliability:
        if (evidence.simulated and evidence.source in cls.LAB_SOURCES):
            return SourceReliability.LABORATORY
        
        return SourceReliability.UNKNOWN


class SourceRule(BaseVerificationRule):
    @property
    def rule_id(self) -> str:
        return "SRC-001"
    
    @property
    def rule_name(self) -> str:
        return "Source Reliability Check"
    
    def evaluate(self, evidence: Evidence) -> RuleResult:
        reliability = SourceClassifier.classify(evidence)

        if reliability == SourceReliability.LABORATORY:
            return RuleResult(
                rule_id = self.rule_id,
                rule_name = self.rule_name,
                status = RuleStatus.PASSED,
                severity = Severity.INFO,
                message = "Recognized laboratory source",
                weight = 2.0
            )
        
        return RuleResult(
            rule_id = self.rule_id,
            rule_name = self.rule_name,
            status = RuleStatus.WARNING,
            severity = Severity.MEDIUM,
            message = "Source provenance not established",
            weight = 2.0
        )