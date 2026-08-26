import jwt

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest
from app.core.security import create_access_token, hash_password, verify_password, create_oauth_state, verify_oauth_state

from fastapi.responses import RedirectResponse
from urllib.parse import urlencode
import httpx

from app.core.config import GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET
from app.core.auth import get_current_user

from app.models.github_account import GitHubAccount

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/register")
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
):
    existing_user = db.query(User).filter(User.email == request.email).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered",
        )

    user = User(
        email=request.email,
        password_hash=hash_password(request.password),
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "User registered successfully",
        "user_id": user.id,
    }


@router.post("/login")
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.email == request.email).first()

    if not user or not verify_password(
        request.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }

@router.get("/github")
def github_login(current_user: User = Depends(get_current_user)):
    state = create_oauth_state(current_user.id)

    params = {
        "client_id": GITHUB_CLIENT_ID,
        "redirect_uri": "http://localhost:8000/auth/github/callback",
        "scope": "repo read:user user:email",
        "state": state,
    }

    github_authorize_url = (
        "https://github.com/login/oauth/authorize?"
        + urlencode(params)
    )

    return RedirectResponse(github_authorize_url)

@router.get("/github/callback")
async def github_callback(code: str, state: str, db: Session = Depends(get_db)):
    try:
        user_id = verify_oauth_state(state)
    except (ValueError, jwt.InvalidTokenError):
        raise HTTPException(
            status_code=400,
            detail="Invalid OAuth state",
        )

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://github.com/login/oauth/access_token",
            data={
                "client_id": GITHUB_CLIENT_ID,
                "client_secret": GITHUB_CLIENT_SECRET,
                "code": code,
            },
            headers={
                "Accept": "application/json",
            },
        )

        token_data = response.json()

        if "access_token" not in token_data:
            raise HTTPException(
                status_code=400,
                detail="GitHub token exchange failed",
            )

        github_access_token = token_data["access_token"]

        github_user_response = await client.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {github_access_token}",
                "Accept": "application/vnd.github+json",
            },
        )

    if github_user_response.status_code != 200:
        raise HTTPException(
            status_code=400,
            detail="Failed to fetch GitHub user",
        )

    github_user = github_user_response.json()

    github_account = (
        db.query(GitHubAccount)
        .filter(GitHubAccount.user_id == user_id)
        .first()
    )

    if github_account:
        github_account.github_user_id = github_user["id"]
        github_account.username = github_user["login"]
        github_account.access_token = github_access_token
    else:
        github_account = GitHubAccount(
            user_id=user_id,
            github_user_id=github_user["id"],
            username=github_user["login"],
            access_token=github_access_token,
        )
        db.add(github_account)

    db.commit()
    db.refresh(github_account)

    return {
        "message": "GitHub account connected successfully",
        "developer_analytics_user_id": user_id,
        "github_id": github_account.github_user_id,
        "github_username": github_account.username,
        "scope": token_data.get("scope"),
    }