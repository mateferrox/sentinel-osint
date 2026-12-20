
import hashlib
import json

from typing import Literal

from pydantic import BaseModel

from app.models.verification import (
    RuleStatus,
    Severity,
    VerificationStatus,
    SourceReliability
)


class ContextRule(BaseModel):
    rule_id: Literal[
        "INT-001",
        "SRC-001",
        "STR-001",
        "CON-001"
    ]
    status: RuleStatus
    severity: Severity


class ContextEvidence(BaseModel):
    evidence_id: str
    status: VerificationStatus
    quality_score: float | None
    source_reliability: SourceReliability
    rules: list[ContextRule]


class IntelligenceContext(BaseModel):
    simulated: bool = True
    total_evidences: int
    included_evidences: int
    truncated: bool
    evidences: list[ContextEvidence]


class ContextBuilder:

    def __init__(
        self,
        max_evidences: int = 20,
        max_context_chars: int = 16000
    ):
        self.max_evidences = max_evidences
        self.max_context_chars = (max_context_chars)

    def build(self,reports: list[dict]) -> IntelligenceContext:
        if any(
            report.get("simulated") is not True
            for report in reports
        ):
            raise ValueError("Only laboratory reports are supported")

        evidences = []

        for index, report in enumerate(reports[:self.max_evidences], start=1):

            rules = [
                ContextRule(
                    rule_id=rule["rule_id"],
                    status=rule["status"],
                    severity=rule["severity"]
                )
                for rule in report["rules"]
            ]

            evidence = ContextEvidence(
                evidence_id=f"EV-{index:03d}",
                status=report["status"],
                quality_score=report.get("quality_score"),
                source_reliability=report["source_reliability"],
                rules=rules
            )

            evidences.append(evidence)

        context = IntelligenceContext(
            total_evidences=len(reports),
            included_evidences=len(evidences),
            truncated = (len(reports) > len(evidences)
            ),
            evidences=evidences
        )

        while (len(self.serialize(context)) > self.max_context_chars and context.evidences):
            context.evidences.pop()
            context.included_evidences = len(context.evidences)
            context.truncated = True

        if (len(self.serialize(context)) > self.max_context_chars):
            raise ValueError("Context exceeds configured limit")

        return context

    @staticmethod
    def serialize(context: IntelligenceContext) -> str:

        return json.dumps(
            context.model_dump(mode = "json"),
            sort_keys = True,
            ensure_ascii = False,
            separators = (",", ":")
        )

    @classmethod
    def calculate_hash(cls,context: IntelligenceContext) -> str:
        serialized = cls.serialize(context)

        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()