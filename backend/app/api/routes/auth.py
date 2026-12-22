from uuid import uuid4
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool
from app.db.session import get_db
from app.security.models import UserRecord, SessionRecord
from app.security.tokens import passwords, issue
from app.security.access import Principal, current_user, unauthorized, audit
from app.security.limits import login_limit

router = APIRouter(prefix="/auth", tags=["Authentication"])
DUMMY_HASH = passwords.hash(str(uuid4()))


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=128)


@router.post("/login")
async def login(data: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    login_limit.check(request.client.host if request.client else "unknown")
    username = data.username.strip().casefold()

    async with db.begin():
        user = await db.scalar(select(UserRecord).where(UserRecord.username == username))
        digest = user.password_hash if user is not None else DUMMY_HASH

        # Avoid blocking the asyncio event loop during Argon2.
        valid = await run_in_threadpool(passwords.verify, data.password, digest)
        if not valid or user is None or not user.active:
            audit(db, None, "login_failed")
            response = None
        else:
            token, sid, expires = issue(user.id)
            db.add(SessionRecord(id=sid, user_id=user.id, expires_at=expires))
            audit(db, user.id, "login_ok")
            response = {
                "access_token": token,
                "token_type": "bearer",
                "expires_in": 900
            }
            
    if response is None:
        raise unauthorized()
    return response


@router.get("/me")
async def me(user: Principal = Depends(current_user)):
    return {
        "username": user.username,
        "role": user.role
    }


@router.post("/logout", status_code=204)
async def logout(user: Principal = Depends(current_user), db: AsyncSession = Depends(get_db)):
    async with db.begin():
        await db.execute(update(SessionRecord).where(
            SessionRecord.id == user.session_id,
            SessionRecord.user_id == user.user_id,
        ).values(revoked=True))
        audit(db, user.user_id, "logout")