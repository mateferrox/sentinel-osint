from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4
from pydantic import BaseModel, Field


class RuleStatus(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    WARNING = "warning"
    SKIPPED = "skipped"


class Severity(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class VerificationStatus(str, Enum):
    VALID = "valid"
    INVALID = "invalid"
    NEEDS_REVIEW = "needs_review"
    INSUFFICIENT_DATA = "insufficient_data"


class SourceReliability(str, Enum):
    AUTHORIZED = "authorized"
    LABORATORY = "laboratory"
    UNKNOWN = "unknown"
    UNTRUSTED = "untrusted"


class RuleResult(BaseModel):
    rule_id: str
    rule_name: str
    status: RuleStatus
    severity: Severity
    message: str
    weight: float = Field(default = 1.0, gt = 0)


class VerificationReport(BaseModel):
    verification_id: str = Field(default_factory = lambda: str(uuid4()))
    evidence_id: str
    status: VerificationStatus
    source_reliability: SourceReliability
    quality_score: float | None = None
    rules: list[RuleResult] = Field(default_factory = list)
    requires_human_review: bool = True
    simulated: bool = True