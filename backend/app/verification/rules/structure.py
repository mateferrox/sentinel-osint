from pydantic import ValidationError
from app.models.evidence import Evidence
from app.models.search import SocialProfile
from app.models.verification import (RuleResult, RuleStatus, Severity)
from app.verification.base import (BaseVerificationRule)
from app.utils.normalization import normalize_url


class StructureRule(BaseVerificationRule):

    @property
    def rule_id(self) -> str:
        return "STR-001"
    
    @property
    def rule_name(self) -> str:
        return "Evidence Structure Check"
    
    def evaluate(self, evidence: Evidence) -> RuleResult:
        errors = []

        try:
            profile = SocialProfile.model_validate(evidence.raw_data)

            if not profile.username.strip():
                errors.append("Empty username")
            
            if not profile.display_name.strip():
                errors.append("Empty display name")
            
            normalize_url(profile.url)
        
        except ValidationError:
            errors.append("Invalid profile schema")
        
        except ValueError:
            errors.append("Invalid profile URL")
        
        valid = not errors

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
                else Severity.HIGH
            ),

            message = (
                "Evidence structure is valid"
                if valid
                else "; ".join(errors)
            ),

            weight = 3.0
        )
        