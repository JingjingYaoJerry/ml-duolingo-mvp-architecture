from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session, selectinload

from app.db.session import get_db
from app.deps import get_current_user
from app.models import User, Path, Lesson, LessonStep

router = APIRouter(prefix="/learn", tags=["learning"])


class StepOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_index: int
    exercise_type: str
    payload: dict


class LessonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    steps: list[StepOut]


class UnitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    order_index: int
    lessons: list[LessonOut]


class PathOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    units: list[UnitOut]


class PathSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str


@router.get("/paths", response_model=list[PathSummary])
def list_paths(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> list[Path]:
    return db.query(Path).order_by(Path.id).all()


@router.get("/paths/{slug}", response_model=PathOut)
def get_path(
    slug: str,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> Path:
    path = (
        db.query(Path)
        .filter(Path.slug == slug)
        .options(selectinload(Path.units).selectinload("lessons").selectinload("steps"))
        .first()
    )
    if not path:
        raise HTTPException(status_code=404, detail="Path not found")
    return path


@router.get("/lessons/{lesson_id}", response_model=LessonOut)
def get_lesson(
    lesson_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> Lesson:
    lesson = (
        db.query(Lesson).filter(Lesson.id == lesson_id).options(selectinload(Lesson.steps)).first()
    )
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.get("/steps/{step_id}", response_model=StepOut)
def get_step(
    step_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> LessonStep:
    step = db.get(LessonStep, step_id)
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")
    return step
