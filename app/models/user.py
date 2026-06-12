from datetime import datetime

from sqlalchemy import BigInteger, Integer, String, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    group_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False, default="Новичок")
    username: Mapped[str | None] = mapped_column(String(255), nullable=True)
    money: Mapped[int] = mapped_column(Integer, nullable=False, default=500)
    energy: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    health: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    wanted_level: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    rank_id: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    bank_balance: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_daily: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_users_telegram_group", "telegram_id", "group_id", unique=True),
    )
