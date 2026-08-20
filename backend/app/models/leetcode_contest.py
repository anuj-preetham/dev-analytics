from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class LeetCodeContest(Base):
    __tablename__ = "leetcode_contests"

    id: Mapped[int] = mapped_column(primary_key=True)
    leetcode_contest_id: Mapped[int] = mapped_column(
        unique=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )
    start_time: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )
    duration_seconds: Mapped[int] = mapped_column(nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)

    participations = relationship(
        "LeetCodeContestParticipation",
        back_populates="contest",
    )