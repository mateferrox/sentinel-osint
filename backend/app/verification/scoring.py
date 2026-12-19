from app.models.verification import (RuleResult, RuleStatus, Severity, VerificationStatus)

class ScoringEngine:

    STATUS_VALUES = {
        RuleStatus.PASSED: 1.0,
        RuleStatus.WARNING: 0.5,
        RuleStatus.FAILED: 0.0
    }

    def calculate(self, results: list[RuleResult]) -> float | None:
        weighted_score = 0.0
        total_weight = 0.0

        for result in results:
            if result.status == RuleStatus.SKIPPED:
                continue
            
            value = self.STATUS_VALUES[result.status]
            weighted_score += (value * result.weight)
            total_weight += result.weight
        
        if total_weight == 0:
            return None
        
        return round(weighted_score / total_weight * 100, 2)
    
    def classify(self, results: list[RuleResult]) -> VerificationStatus:
        active_results = [
            result
            for result in results
            if result.status != RuleStatus.SKIPPED
        ]

        if not active_results:
            return VerificationStatus.INSUFFICIENT_DATA
        
        for result in active_results:
            if (result.status == RuleStatus.FAILED and result.severity == Severity.CRITICAL):
                return VerificationStatus.INVALID
        
        if any (
            result.status in (
                RuleStatus.WARNING,
                RuleStatus.FAILED,
                RuleStatus.SKIPPED
            )
            for result in results
        ):
            return VerificationStatus.NEEDS_REVIEW

        return VerificationStatus.VALID