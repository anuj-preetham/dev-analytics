from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class LeetCodeContestParticipation(Base):
    __tablename__ = "leetcode_contest_participations"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(
        ForeignKey("leetcode_accounts.id"),
        nullable=False,
    )
    contest_id: Mapped[int] = mapped_column(
        ForeignKey("leetcode_contests.id"),
        nullable=False,
    )
    rank: Mapped[int | None] = mapped_column(nullable=True)
    rating: Mapped[int | None] = mapped_column(nullable=True)
    problems_solved: Mapped[int | None] = mapped_column(nullable=True)

    account = relationship(
        "LeetCodeAccount",
        back_populates="contest_participations",
    )
    contest = relationship(
        "LeetCodeContest",
        back_populates="participations",
    )