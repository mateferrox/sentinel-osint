from app.verification.base import (BaseVerificationRule)
from app.verification.rules.integrity import (IntegrityRule)
from app.verification.rules.source import (SourceRule)
from app.verification.rules.structure import (StructureRule)
from app.verification.rules.consistency import (ConsistencyRule)

class RuleRegistry:

    def __init__(self):
        self._rules: dict[str, BaseVerificationRule] = {}
    
    def register(self, rule: BaseVerificationRule) -> None:
        if rule.rule_id in self._rules:
            raise ValueError(f"Duplicate rule: {rule.rule_id}")
        
        self._rules[rule.rule_id] = rule
    
    def get(self, rule_id: str) -> BaseVerificationRule | None:
        return self._rules.get(rule_id)
    
    def get_all(self) -> list[BaseVerificationRule]:
        return list(self._rules.values())


def create_default_rule_registry() -> RuleRegistry:
    registry = RuleRegistry()

    registry.register(IntegrityRule())
    registry.register(SourceRule())
    registry.register(StructureRule())
    registry.register(ConsistencyRule())

    return registry