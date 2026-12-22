from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.models import AnalysisRecord
from app.db.session import get_db
from app.main import app
from app.security.models import AnalysisOwner, UserRecord
from app.security.tokens import passwords, secret, issue, decode
from app.security.limits import login_limit, FixedWindow
from fastapi import HTTPException


# Only the disposable SQLite tests use this compiler variant.
@compiles(JSONB, "sqlite")
def jsonb_for_sqlite(type_, compiler, **kw):
    return "JSON"


@pytest_asyncio.fixture
async def lab(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "ab" * 32)  # Test only.
    secret.cache_clear()
    login_limit.counts.clear()
    engine = create_async_engine("sqlite+aiosqlite://")
    factory = async_sessionmaker(engine, expire_on_commit=False)
    aid, orphan, alice, bob, viewer = [str(uuid4()) for _ in range(5)]
    digest = passwords.hash("test-only-password-123")
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with factory.begin() as db:
            db.add_all([
                UserRecord(id=alice, username="alice", password_hash=digest, role="analyst"),
                UserRecord(id=bob, username="bob", password_hash=digest, role="analyst"),
                UserRecord(id=viewer, username="viewer", password_hash=digest, role="viewer"),
                AnalysisRecord(id=aid, status="completed", simulated=True, summary={}),
                AnalysisRecord(id=orphan, status="completed", simulated=True, summary={}),
            ])
            await db.flush()
            db.add(AnalysisOwner(analysis_id=aid, user_id=alice))

        async def override():
            async with factory() as db:
                yield db

        app.dependency_overrides[get_db] = override
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            yield client, aid, orphan
    finally:
        app.dependency_overrides.pop(get_db, None)
        secret.cache_clear()
        await engine.dispose()


async def headers(client, username):
    login = await client.post("/api/v1/auth/login",
                             json={"username": username, "password": "test-only-password-123"})
    assert login.status_code == 200, login.text
    return {"Authorization": "Bearer " + login.json()["access_token"]}


@pytest.mark.asyncio
async def test_authentication_and_isolation(lab):
    client, aid, orphan = lab
    assert (await client.get("/api/v1/analyses/")).status_code == 401
    alice = await headers(client, "alice")
    bob = await headers(client, "bob")

    own = await client.get("/api/v1/analyses/", headers=alice)
    assert own.status_code == 200
    assert [r["analysis_id"] for r in own.json()["items"]] == [aid]
    assert (await client.get("/api/v1/analyses/", headers=bob)).json()["items"] == []
    for path in [f"/analyses/{aid}", f"/graph/{aid}"]:
        assert (await client.get("/api/v1" + path, headers=bob)).status_code == 404
    assert (await client.get("/api/v1/analyses/" + orphan, headers=alice)).status_code == 404
    assert (await client.post("/api/v1/intelligence/analyses/" + aid, headers=bob)).status_code == 404
    assert (await client.get("/api/v1/graph/" + aid, headers=alice)).status_code == 200

    assert (await client.post("/api/v1/auth/logout", headers=alice)).status_code == 204
    assert (await client.get("/api/v1/auth/me", headers=alice)).status_code == 401


@pytest.mark.asyncio
async def test_viewer_cannot_write(lab):
    client, aid, _ = lab
    viewer = await headers(client, "viewer")
    response = await client.post("/api/v1/search/", headers=viewer, json={
        "first_name": "Mario", "last_name": "Rossi", "authorized": True
    })
    assert response.status_code == 403
    assert (await client.post("/api/v1/intelligence/analyses/" + aid, headers=viewer)).status_code == 403


@pytest.mark.asyncio
async def test_wrong_password(lab):
    client, _, _ = lab
    response = await client.post("/api/v1/auth/login", json={"username": "alice", "password": "wrong"})
    assert response.status_code == 401
    assert response.headers["cache-control"] == "no-store"


def test_jwt_validation(monkeypatch):
    import jwt
    secret.cache_clear()
    monkeypatch.setenv("JWT_SECRET", "ab" * 32)
    try:
        uid = str(uuid4())
        token, sid, _ = issue(uid)
        assert decode(token) == (uid, sid)
        parts = token.split(".")
        parts[2] = ("A" if parts[2][0] != "A" else "B") + parts[2][1:]
        with pytest.raises(jwt.InvalidTokenError):
            decode(".".join(parts))
    finally:
        secret.cache_clear()


def test_rate_limit():
    limiter = FixedWindow(2, 60)
    limiter.check("test")
    limiter.check("test")
    with pytest.raises(HTTPException) as exc:
        limiter.check("test")
    assert exc.value.status_code == 429