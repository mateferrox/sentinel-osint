from pydantic import ValidationError
from app.models.evidence import Evidence
from app.models.search import SocialProfile
from app.models.verification import (RuleResult, RuleStatus, Severity)
from app.verification.base import (BaseVerificationRule)
from app.services.normalization_service import (NormalizationService)


class ConsistencyRule(BaseVerificationRule):

    @property
    def rule_id(self) -> str:
        return "CON-001"
    
    @property
    def rule_name(self) -> str:
        return "Evidence Consistency Check"
    
    def evaluate(self, evidence: Evidence) -> RuleResult:
        issues = []

        try:
            original = SocialProfile.model_validate(evidence.raw_data)
            normalized = SocialProfile.model_validate(evidence.normalized_data)
            expected = (NormalizationService().normalize_profile(original))

            if original.platform != evidence.platform:
                issues.append("Platform mismatch")
            
            if original.source != evidence.source:
                issues.append("Source mismatch")
            
            if original.url != evidence.source_url:
                issues.append("Source URL mismatch")
            
            fields = [
                "platform",
                "source",
                "username",
                "display_name",
                "url",
                "normalized"
            ]

            for field in fields:
                expected_value = getattr(expected, field)
                actual_value = getattr(normalized, field)

                if expected_value != actual_value:
                    issues.append(f"Normalized {field} mismatch")
        
        except (ValidationError, ValueError):
            issues.append("Invalid evidence data")
        
        valid = not issues

        return RuleResult(
            rule_id=self.rule_id,
            rule_name=self.rule_name,

            status=(
                RuleStatus.PASSED
                if valid
                else RuleStatus.FAILED
            ),

            severity=(
                Severity.INFO
                if valid
                else Severity.HIGH
            ),

            message=(
                "Evidence is internally consistent"
                if valid
                else "; ".join(issues)
            ),

            weight=3.0
        )
