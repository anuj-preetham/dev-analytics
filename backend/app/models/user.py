from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base

github_account = relationship(
    "GitHubAccount",
    back_populates="user",
    uselist=False,
)

leetcode_account = relationship(
    "LeetCodeAccount",
    back_populates="user",
    uselist=False,
)

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    github_account = relationship(
        "GitHubAccount",
        back_populates="user",
        uselist=False,
    )

    leetcode_account = relationship(
        "LeetCodeAccount",
        back_populates="user",
        uselist=False,
    )