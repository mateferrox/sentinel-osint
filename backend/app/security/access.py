from dataclasses import dataclass
from datetime import datetime, timezone
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.security.models import AnalysisOwner, AuditRecord, SessionRecord, UserRecord
from app.security.tokens import decode

bearer = HTTPBearer(auto_error = False)


@dataclass(frozen=True)
class Principal:
    user_id: str
    username: str
    role: str
    session_id: str


def unauthorized() -> HTTPException:
    return HTTPException(401, "Authentication required", headers={
        "WWW-Authenticate": "Bearer",
        "Cache-Control": "no-store",
    })


async def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: AsyncSession = Depends(get_db)) -> Principal:
    if credentials is None:
        raise unauthorized()
    
    try:
        uid, sid = decode(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized()
    
    async with db.begin():
        result = await db.execute(
            select(UserRecord, SessionRecord)
            .join(SessionRecord, SessionRecord.user_id == UserRecord.id)
            .where(
                UserRecord.id == uid, UserRecord.active.is_(True),
                UserRecord.role.in_(["analyst", "viewer"]),
                SessionRecord.id == sid, SessionRecord.revoked.is_(False),
                SessionRecord.expires_at > datetime.now(timezone.utc)
            )
        )
        row = result.one_or_none()
        if row is None:
            raise unauthorized()
        
        user, session = row
        return Principal(user.id, user.username, user.role, session.id)


async def analyst(user: Principal = Depends(current_user)) -> Principal:
    if user.role != "analyst":
        raise HTTPException(403, "Analyst role required")
    return user


async def require_owner(db: AsyncSession, aid: str, user: Principal) -> None:
    result = await db.scalar(select(AnalysisOwner.analysis_id).where(
        AnalysisOwner.analysis_id == aid, AnalysisOwner.user_id == user.user_id
    ))
    if result is None:
        raise HTTPException(404, "Analysis not found")


def audit(db: AsyncSession, user_id: str | None, action: str, resource_id: str | None = None) -> None:
    db.add(AuditRecord(user_id=user_id, action=action, resource_id=resource_id))