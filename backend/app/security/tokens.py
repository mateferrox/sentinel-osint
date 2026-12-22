from datetime import datetime, timedelta, timezone
from functools import lru_cache
from uuid import UUID, uuid4
import jwt
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from pwdlib import PasswordHash

ISSUER = "sentinel-lab"
AUDIENCE = "sentinel-api"
TTL = timedelta(minutes = 15)
passwords = PasswordHash.recommended()


class SecuritySettings(BaseSettings):
    jwt_secret: SecretStr
    model_config = SettingsConfigDict(env_file = ".env", extra = "ignore")


@lru_cache
def secret() -> str:
    value = SecuritySettings().jwt_secret.get_secret_value()

    # Generate with secrets.token_hex(32). Length alone cannot ensure entropy.
    if len(value) < 64:
        raise RuntimeError("JWT_SECRET must be a randomly generated secret")
    return value


def issue(user_id: str) -> tuple[str, str, datetime]:
    now = datetime.now(timezone.utc)
    expires = now + TTL
    sid = str(uuid4())
    token = jwt.encode({
        "sub": user_id,
        "jti": sid,
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": expires
    },
    secret(),
    algorithm = "HS256")

    return token, sid, expires


def decode(token: str) -> tuple[str, str]:
    claims = jwt.decode(token, secret(), algorithms = ["HS256"], issuer = ISSUER, audience = AUDIENCE, options = {
        "require": ["sub", "jti", "aud", "iat", "exp"]
    })
    return str(UUID(claims["sub"])), str(UUID(claims["jti"]))