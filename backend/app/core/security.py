from datetime import datetime, timedelta, timezone
import os
from app.core.config import SECRET_KEY
import jwt
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# print(SECRET_KEY)  # Debugging line to check if SECRET_KEY is loaded correctly

def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)


def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expire,
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def create_oauth_state(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=10)

    payload = {
        "sub": str(user_id),
        "purpose": "github_oauth",
        "exp": expire,
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def verify_oauth_state(state: str) -> int:
    payload = jwt.decode(
        state,
        SECRET_KEY,
        algorithms=[ALGORITHM],
    )

    if payload.get("purpose") != "github_oauth":
        raise ValueError("Invalid OAuth state")

    return int(payload["sub"])

