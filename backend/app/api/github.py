from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.db.database import SessionLocal
from app.models.github_account import GitHubAccount
from app.models.user import User
from app.services.github import sync_repositories, sync_commits


router = APIRouter(prefix="/github", tags=["GitHub"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/sync")
async def sync_github(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    github_account = (
        db.query(GitHubAccount)
        .filter(
            GitHubAccount.user_id == current_user.id
        )
        .first()
    )

    if not github_account:
        raise HTTPException(
            status_code=404,
            detail="GitHub account not connected",
        )

    try:
        repository_count = await sync_repositories(
            db,
            github_account,
        )

        commit_count = await sync_commits(
            db,
            github_account,
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error),
        )

    return {
        "message": "GitHub synchronization completed",
        "repositories_synced": repository_count,
        "commits_synced": commit_count,
    }