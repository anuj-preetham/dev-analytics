from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class LeetCodeProblemTopic(Base):
    __tablename__ = "leetcode_problem_topics"

    id: Mapped[int] = mapped_column(primary_key=True)
    problem_id: Mapped[int] = mapped_column(
        ForeignKey("leetcode_problems.id"),
        nullable=False,
    )
    topic_id: Mapped[int] = mapped_column(
        ForeignKey("leetcode_topics.id"),
        nullable=False,
    )

    problem = relationship(
        "LeetCodeProblem",
        back_populates="problem_topics",
    )
    topic = relationship(
        "LeetCodeTopic",
        back_populates="problem_topics",
    )