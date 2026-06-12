from sqlalchemy import BigInteger, Integer, ForeignKey, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone

from app.db.base import Base


class PvPBattle(Base):
    __tablename__ = "pvp_battles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    group_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    attacker_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    defender_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    winner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)
    attacker_damage: Mapped[int] = mapped_column(Integer, nullable=False)
    defender_damage: Mapped[int] = mapped_column(Integer, nullable=False)
    reward: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        Index("ix_battles_group", "group_id"),
        Index("ix_battles_attacker", "attacker_id"),
        Index("ix_battles_defender", "defender_id"),
    )
