from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class LeetCodeSubmission(Base):
    __tablename__ = "leetcode_submissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    leetcode_submission_id: Mapped[int] = mapped_column(
        unique=True,
        nullable=False,
    )
    account_id: Mapped[int] = mapped_column(
        ForeignKey("leetcode_accounts.id"),
        nullable=False,
    )
    problem_id: Mapped[int] = mapped_column(
        ForeignKey("leetcode_problems.id"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    language: Mapped[str] = mapped_column(
        String(100),
        nullable=True,
    )
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    account = relationship(
        "LeetCodeAccount",
        back_populates="submissions",
    )
    problem = relationship(
        "LeetCodeProblem",
        back_populates="submissions",
    )