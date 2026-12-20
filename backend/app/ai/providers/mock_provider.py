from app.ai.providers.base import (BaseAIProvider)
from app.ai.context_builder import (IntelligenceContext)
from app.models.intelligence import (AIProviderResult, IntelligenceOutput, IntelligenceFinding, FindingCategory, FindingSeverity, TokenUsage)
from app.models.verification import (RuleStatus)


class MockAIProvider(BaseAIProvider):

    RULE_CATEGORIES = {
        "INT-001": FindingCategory.INTEGRITY,
        "SRC-001": FindingCategory.SOURCE,
        "STR-001": FindingCategory.STRUCTURE,
        "CON-001": FindingCategory.CONSISTENCY
    }

    @property
    def name(self) -> str:
        return "mock"

    async def generate(self, context: IntelligenceContext) -> AIProviderResult:
        findings = []

        for evidence in context.evidences:
            for rule in evidence.rules:
                if rule.status == RuleStatus.PASSED:
                    continue

                findings.append(
                    IntelligenceFinding(
                        category = self.RULE_CATEGORIES[rule.rule_id],
                        severity = FindingSeverity(rule.severity.value),
                        title = (f"Anomalia {rule.rule_id}"),
                        explanation = (
                            f"La regola {rule.rule_id} "
                            f"ha restituito lo stato "
                            f"{rule.status.value}."
                        ),
                        evidence_ids = [evidence.evidence_id]
                    )
                )
        
        limitations = [
            "Dataset sintetico di laboratorio.",
            "Report generato dal provider simulato.",
            "Identità personali non verificate."
        ]

        if context.truncated:
            limitations.append(
                "Il contesto contiene soltanto "
                "una parte delle evidenze."
            )
        
        output = IntelligenceOutput(
            executive_summary = (
                f"Analizzate "
                f"{context.included_evidences} "
                f"evidenze su "
                f"{context.total_evidences}. "
                f"Rilevate {len(findings)} "
                f"anomalie tecniche."
            ),
            findings = findings,
            limitations = limitations,
            recommendations = [
                "Eseguire una revisione umana.",
                "Controllare le regole non superate."
            ]
        )

        return AIProviderResult(
            output = output,
            provider = self.name,
            model = "sentinel-mock-v1",
            usage = TokenUsage(input_tokens = 0, output_tokens = 0, total_tokens = 0)
        )
