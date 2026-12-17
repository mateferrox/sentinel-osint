from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4
from pydantic import BaseModel, Field
from app.models.search import Platform


class EvidenceType(str, Enum):
    PROFILE = "profile"
    DOCUMENT = "document"
    WEBSITE = "website"
    METADATA = "metadata"


class EvidenceStatus(str, Enum):
    UVERIFIED = "unverified"
    VERIFIED = "verified"
    REJECTED = "rejected"


class Evidence(BaseModel):
    evidence_id: str = Field(
        default_factory = lambda: str(uuid4())
    )
    evidence_type: EvidenceType
    platform: Platform
    source: str
    source_url: str
    collected_at: datetime = Field(
        default_factory = lambda: datetime.now(timezone.utc)
    )
    raw_data: dict[str, Any]
    normalized_data: dict[str, Any]
    content_hash: str
    status: EvidenceStatus = (EvidenceStatus.UVERIFIED)
    simulated: bool = True