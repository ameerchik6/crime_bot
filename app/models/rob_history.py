from datetime import datetime

from sqlalchemy import BigInteger, Integer, Boolean, DateTime, Index, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class RobHistory(Base):
    __tablename__ = "rob_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    group_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    attacker_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    victim_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    success: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now()
    )

    __table_args__ = (
        Index("ix_rob_history_group", "group_id"),
        Index("ix_rob_history_attacker", "attacker_id"),
        Index("ix_rob_history_victim", "victim_id"),
    )
