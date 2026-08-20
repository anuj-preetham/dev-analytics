from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class LeetCodeTopic(Base):
    __tablename__ = "leetcode_topics"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    problem_topics = relationship(
        "LeetCodeProblemTopic",
        back_populates="topic",
    )