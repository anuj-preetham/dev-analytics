from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class GitHubCommit(Base):
    __tablename__ = "github_commits"

    id: Mapped[int] = mapped_column(primary_key=True)
    github_commit_sha: Mapped[str] = mapped_column(
        String(40),
        unique=True,
        nullable=False,
    )
    repository_id: Mapped[int] = mapped_column(
        ForeignKey("github_repositories.id"),
        nullable=False,
    )
    author: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    committed_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    repository = relationship(
        "GitHubRepository",
        back_populates="commits",
    )