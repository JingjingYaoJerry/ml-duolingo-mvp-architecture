from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.progress import UserStats, UserLessonProgress, UserDailyXp
    from app.models.attempt import Attempt
    from app.models.srs import UserSrsItem


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    timezone: Mapped[str] = mapped_column(String(64), default="UTC")
    subscription_tier: Mapped[str] = mapped_column(String(32), default="free")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    stats: Mapped[UserStats] = relationship(back_populates="user", uselist=False)
    lesson_progress: Mapped[list[UserLessonProgress]] = relationship(back_populates="user")
    attempts: Mapped[list[Attempt]] = relationship(back_populates="user")
    srs_items: Mapped[list[UserSrsItem]] = relationship(back_populates="user")
    daily_xp: Mapped[list[UserDailyXp]] = relationship(back_populates="user")
