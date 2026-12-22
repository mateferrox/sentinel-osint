from datetime import datetime
from uuid import uuid4
from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class UserRecord(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key = True, default = lambda: str(uuid4()))
    username: Mapped[str] = mapped_column(String(80), unique = True)
    password_hash: Mapped[str] = mapped_column(String(512))
    role: Mapped[str] = mapped_column(String(20), default = "analyst")
    active: Mapped[bool] = mapped_column(Boolean, default = True)


class SessionRecord(Base):
    __tablename__ = "auth_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key = True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete = "CASCADE"), index = True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone = True))
    revoked: Mapped[bool] = mapped_column(Boolean, default = False)


class AnalysisOwner(Base):
    __tablename__ = "analysis_owner"

    analysis_id: Mapped[str] = mapped_column(ForeignKey("analyses.id", ondelete = "CASCADE"), primary_key = True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete = "RESTRICT"), index = True)


class AuditRecord(Base):
    __tablename__ = "audit_events"

    id: Mapped[str] = mapped_column(String(36), primary_key = True, default = lambda: str(uuid4()))
    user_id: Mapped[str | None] = mapped_column(String(36), index = True)
    action: Mapped[str] = mapped_column(String(48))
    resource_id: Mapped[str | None] = mapped_column(String(36))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone = True), server_default = func.now())