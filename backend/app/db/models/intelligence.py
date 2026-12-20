from datetime import datetime
from typing import Any
from sqlalchemy import (String, Boolean, DateTime, ForeignKey)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import (Mapped, mapped_column)
from app.db.base import Base



class IntelligenceRecord(Base):
    __tablename__ = "intelligence_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key = True)
    analysis_id: Mapped[str] = mapped_column(ForeignKey("analyses.id", ondelete = "CASCADE"), index = True)
    provider: Mapped[str] = mapped_column(String(30), nullable = False)
    model: Mapped[str] = mapped_column(String(150), nullable = False)
    prompt_version: Mapped[str] = mapped_column(String(20), nullable = False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable = False)
    simulated: Mapped[bool] = mapped_column(Boolean, nullable = False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable = False)
    context: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable = False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone = True), nullable = False, index = True)