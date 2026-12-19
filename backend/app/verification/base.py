from abc import ABC, abstractmethod
from app.models.evidence import Evidence
from app.models.verification import RuleResult


class BaseVerificationRule(ABC):

    @property
    @abstractmethod
    def rule_id(self) -> str:
        pass

    @property
    @abstractmethod
    def rule_name(self) -> str:
        pass

    @abstractmethod
    def evaluate(self, evidence: Evidence) -> RuleResult:
        pass