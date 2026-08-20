from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class LeetCodeProblem(Base):
    __tablename__ = "leetcode_problems"

    id: Mapped[int] = mapped_column(primary_key=True)
    leetcode_id: Mapped[int] = mapped_column(
        Integer,
        unique=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    title_slug: Mapped[str] = mapped_column(
        String(500),
        unique=True,
        nullable=False,
    )
    difficulty: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    url: Mapped[str] = mapped_column(String(500), nullable=False)

    submissions = relationship(
        "LeetCodeSubmission",
        back_populates="problem",
    )
    problem_topics = relationship(
        "LeetCodeProblemTopic",
        back_populates="problem",
    )