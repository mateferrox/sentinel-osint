import logging
from app.models.evidence import Evidence
from app.models.verification import (RuleResult, RuleStatus, Severity, VerificationReport)
from app.verification.registry import (RuleRegistry)
from app.verification.scoring import (ScoringEngine)
from app.verification.rules.source import (SourceClassifier)

logger = logging.getLogger(__name__)


class VerificationEngine:

    def __init__(self, registry: RuleRegistry):
        self.registry = registry
        self.scoring = ScoringEngine()

    def evaluate(self, evidence: Evidence) -> VerificationReport:
        results = []

        for rule in self.registry.get_all():
            try:
                result = rule.evaluate(evidence)
            except:
                logger.exception("Verification rule %s failed", rule.rule_id)

                result = RuleResult(
                    rule_id = rule.rule_id,
                    rule_name = rule.rule_name,
                    status = RuleStatus.SKIPPED,
                    severity = Severity.HIGH,
                    message = "Rule execution error"
                )
            
            results.append(result)
        
        score = self.scoring.calculate(results)
        status = self.scoring.classify(results)
        reliability = SourceClassifier.classify(evidence)

        return VerificationReport(
            evidence_id = evidence.evidence_id,
            status = status,
            source_reliability = reliability,
            quality_score = score,
            rules = results,
            requires_human_review = True,
            simulated = evidence.simulated
        )