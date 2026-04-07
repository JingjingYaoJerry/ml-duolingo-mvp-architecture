from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user
from app.models import User, UserSrsItem, Skill, LessonStep, lesson_step_skills

router = APIRouter(prefix="/review", tags=["review"])


class ReviewItemOut(BaseModel):
    skill_id: int
    skill_slug: str
    skill_title: str
    sample_step_id: int | None


class ReviewQueueOut(BaseModel):
    items: list[ReviewItemOut]


@router.get("/queue", response_model=ReviewQueueOut)
def review_queue(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
    limit: int = 10,
) -> ReviewQueueOut:
    now = datetime.now(timezone.utc)
    rows = (
        db.query(UserSrsItem, Skill)
        .join(Skill, Skill.id == UserSrsItem.skill_id)
        .filter(UserSrsItem.user_id == user.id)
        .filter(UserSrsItem.next_review_at.isnot(None))
        .filter(UserSrsItem.next_review_at <= now)
        .order_by(UserSrsItem.next_review_at.asc())
        .limit(limit)
        .all()
    )
    items: list[ReviewItemOut] = []
    for srs, skill in rows:
        step_id = (
            db.query(LessonStep.id)
            .join(lesson_step_skills, LessonStep.id == lesson_step_skills.c.lesson_step_id)
            .filter(lesson_step_skills.c.skill_id == skill.id)
            .order_by(LessonStep.id)
            .limit(1)
            .scalar()
        )
        items.append(
            ReviewItemOut(
                skill_id=skill.id,
                skill_slug=skill.slug,
                skill_title=skill.title,
                sample_step_id=step_id,
            )
        )
    return ReviewQueueOut(items=items)
