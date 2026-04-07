from __future__ import annotations

from sqlalchemy import (
    String,
    Text,
    Integer,
    ForeignKey,
    Table,
    Column,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

skill_prerequisites = Table(
    "skill_prerequisites",
    Base.metadata,
    Column("skill_id", ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True),
    Column("prerequisite_skill_id", ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True),
)

lesson_step_skills = Table(
    "lesson_step_skills",
    Base.metadata,
    Column("lesson_step_id", ForeignKey("lesson_steps.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_id", ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True),
)


class Path(Base):
    __tablename__ = "paths"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))

    units: Mapped[list[Unit]] = relationship(
        back_populates="path", order_by="Unit.order_index"
    )


class Unit(Base):
    __tablename__ = "units"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    path_id: Mapped[int] = mapped_column(ForeignKey("paths.id", ondelete="CASCADE"), index=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    title: Mapped[str] = mapped_column(String(255))

    path: Mapped[Path] = relationship(back_populates="units")
    lessons: Mapped[list[Lesson]] = relationship(
        back_populates="unit", order_by="Lesson.order_index"
    )


class Lesson(Base):
    __tablename__ = "lessons"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    unit_id: Mapped[int] = mapped_column(ForeignKey("units.id", ondelete="CASCADE"), index=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    slug: Mapped[str] = mapped_column(String(128))
    title: Mapped[str] = mapped_column(String(255))

    __table_args__ = (UniqueConstraint("unit_id", "slug", name="uq_lesson_unit_slug"),)

    unit: Mapped[Unit] = relationship(back_populates="lessons")
    steps: Mapped[list[LessonStep]] = relationship(
        back_populates="lesson", order_by="LessonStep.order_index"
    )


class Skill(Base):
    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class LessonStep(Base):
    __tablename__ = "lesson_steps"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    lesson_id: Mapped[int] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"), index=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    exercise_type: Mapped[str] = mapped_column(String(64), index=True)
    payload: Mapped[dict] = mapped_column(JSONB, default=dict)
    content_version: Mapped[str] = mapped_column(String(32), default="1.0.0")

    lesson: Mapped[Lesson] = relationship(back_populates="steps")
    skills: Mapped[list[Skill]] = relationship(secondary=lesson_step_skills)
