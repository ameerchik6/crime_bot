from sqlalchemy import BigInteger, Integer, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Stats(Base):
    __tablename__ = "stats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    group_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    strength: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    agility: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    intellect: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    charisma: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    stamina: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    __table_args__ = (
        Index("ix_stats_user_group", "user_id", "group_id", unique=True),
    )
