from datetime import datetime
from enum import Enum
from pydantic import BaseModel, ConfigDict


class FindingCategory(str, Enum):
    INTEGRITY = "integrity"
    STRUCTURE = "structure"
    CONSISTENCY = "consistency"
    SOURCE = "source"
    DATA_QUALITY = "data_quality"


class FindingSeverity(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IntelligenceFinding(BaseModel):
    model_config = ConfigDict(extra = "forbid")

    category: FindingCategory
    severity: FindingSeverity
    title: str
    explanation: str
    evidence_ids: list[str]


class IntelligenceOutput(BaseModel):
    model_config = ConfigDict(extra = "forbid")

    executive_summary: str
    findings: list[IntelligenceFinding]
    limitations: list[str]
    recommendations: list[str]


class TokenUsage(BaseModel):
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None


class AIProviderResult(BaseModel):
    output: IntelligenceOutput
    provider: str
    model: str
    usage: TokenUsage


class IntelligenceReport(BaseModel):
    report_id: str
    analysis_id: str
    provider: str
    model: str
    prompt_version: str
    context_hash: str
    simulated: bool
    requires_human_review: bool
    duration_ms: float
    usage: TokenUsage
    output: IntelligenceOutput
    created_at: datetime