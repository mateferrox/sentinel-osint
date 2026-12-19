from datetime import datetime
from typing import Any
from uuid import uuid4
from sqlalchemy import (String, Boolean, DateTime, Float, ForeignKey, UniqueConstraint, ForeignKeyConstraint, func)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import (Mapped, mapped_column)
from app.db.base import Base


class AnalysisRecord(Base):
    __tablename__ = "analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key = True)
    status: Mapped[str] = mapped_column(String(30), nullable = False)
    simulated: Mapped[bool] = mapped_column(Boolean, nullable = False, default = True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone = True), server_default = func.now(), index = True)
    summary: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable = False)


class EvidenceRecord(Base):
    __tablename__ = "evidences"
    __table_args__ = (
        UniqueConstraint("id", "analysis_id", name = "uq_evidence_analysis"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key = True)
    analysis_id: Mapped[str] = mapped_column(ForeignKey("analyses.id", ondelete = "CASCADE"), index = True)
    content_hash: Mapped[str] = mapped_column(String(64), nullable = False)
    collected_at: Mapped[datetime] = mapped_column(DateTime(timezone = True), nullable = False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable = False)


class ProfileRecord(Base):
    __tablename__ = "profiles"
    __table_args__ = (
        ForeignKeyConstraint(
            ["evidence_id", "analysis_id"],
            ["evidences.id", "evidences.analysis_id"],
            ondelete = "CASCADE"
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key = True, default = lambda: str(uuid4()))
    analysis_id: Mapped[str] = mapped_column(ForeignKey("analyses.id", ondelete = "CASCADE"), index = True)
    evidence_id: Mapped[str] = mapped_column(String(36), nullable = False, index = True)
    platform: Mapped[str] = mapped_column(String(30), nullable = False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable = False)


class VerificationRecord(Base):
    __tablename__ = "verification_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key = True)
    evidence_id: Mapped[str] = mapped_column(ForeignKey("evidences.id", ondelete = "CASCADE"), index = True)
    status: Mapped[str] = mapped_column(String(30), nullable = False)
    quality_score: Mapped[float | None] = mapped_column(Float, nullable = True)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable = False)


class ProviderRecord(Base):
    __tablename__ = "provider_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key = True, default = lambda: str(uuid4()))
    analysis_id: Mapped[str] = mapped_column(ForeignKey("analyses.id", ondelete = "CASCADE"), index = True)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable = False) 