from sqlalchemy import BigInteger, Boolean, Integer, String, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    group_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    plate: Mapped[str] = mapped_column(String(10), nullable=False)
    speed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    protection: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    stolen: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    __table_args__ = (
        Index("ix_vehicles_user_group_plate", "user_id", "group_id", "plate", unique=True),
    )
