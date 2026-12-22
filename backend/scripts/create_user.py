import argparse
import asyncio
from getpass import getpass
from app.db.session import AsyncSessionLocal, engine
from app.security.models import UserRecord
from app.security.tokens import passwords


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("username")
    parser.add_argument("--role", choices=["analyst", "viewer"], default="analyst")
    args = parser.parse_args()
    username = args.username.strip().casefold()

    if not 1 <= len(username) <= 80:
        raise SystemExit("Invalid username")
    
    password = getpass("Password (16–128 characters): ")
    if not 16 <= len(password) <= 128 or password != getpass("Repeat password: "):
        raise SystemExit("Password mismatch or invalid length")
    try:
        async with AsyncSessionLocal.begin() as db:
            db.add(UserRecord(username=username, password_hash=passwords.hash(password), role=args.role, active=True))
    finally:
        await engine.dispose()
    print("Account created")


if __name__ == "__main__":
    asyncio.run(main())