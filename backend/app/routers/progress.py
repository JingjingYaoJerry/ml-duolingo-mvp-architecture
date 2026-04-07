from typing import Annotated
import time

from fastapi import APIRouter, Depends, HTTPException
from jsonschema import ValidationError as JsonSchemaError
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.config import settings
from app.contracts.loader import validate_exercise_payload
from app.db.session import get_db
from app.deps import get_current_user
from app.models import User, LessonStep, Attempt, UserLessonProgress
from app.services.grader import grade
from app.services.streak import record_activity
from app.services.srs_service import update_srs_for_skills

router = APIRouter(prefix="/progress", tags=["progress"])

XP_PER_CORRECT = 10


class SubmitBody(BaseModel):
    answer: dict
    client_started_at_ms: int | None = None


class SubmitResult(BaseModel):
    correct: bool
    score: float
    feedback: str | None
    xp_gained: int
    lesson_completed: bool
    total_xp: int
    current_streak: int


class StatsOut(BaseModel):
    total_xp: int
    current_streak: int
    longest_streak: int


@router.post("/steps/{step_id}/submit", response_model=SubmitResult)
def submit_step(
    step_id: int,
    body: SubmitBody,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> SubmitResult:
    step = (
        db.query(LessonStep)
        .options(selectinload(LessonStep.skills))
        .filter(LessonStep.id == step_id)
        .first()
    )
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")

    try:
        validate_exercise_payload(step.exercise_type, step.payload)
    except JsonSchemaError as e:
        raise HTTPException(status_code=500, detail=f"Invalid step payload: {e!s}") from e
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

    latency = None
    if body.client_started_at_ms is not None:
        latency = int(time.time() * 1000) - body.client_started_at_ms

    result = grade(step.exercise_type, step.payload, body.answer)

    attempt = Attempt(
        user_id=user.id,
        lesson_step_id=step.id,
        content_version=step.content_version or settings.content_version,
        answer=body.answer,
        correct=result.correct,
        score=result.score,
        latency_ms=latency,
        grader_meta=result.meta,
    )
    db.add(attempt)

    xp_gain = XP_PER_CORRECT if result.correct else 0
    st = record_activity(db, user, xp_gain)

    skill_ids = [s.id for s in step.skills]
    q = 4 if result.correct else 1
    if skill_ids:
        update_srs_for_skills(db, user.id, skill_ids, q)

    lesson_completed = False
    if result.correct:
        steps = (
            db.query(LessonStep)
            .filter(LessonStep.lesson_id == step.lesson_id)
            .order_by(LessonStep.order_index)
            .all()
        )
        last_step = steps[-1] if steps else None
        if last_step and last_step.id == step.id:
            prog = db.execute(
                select(UserLessonProgress).where(
                    UserLessonProgress.user_id == user.id,
                    UserLessonProgress.lesson_id == step.lesson_id,
                )
            ).scalar_one_or_none()
            if prog is None:
                prog = UserLessonProgress(user_id=user.id, lesson_id=step.lesson_id, crowns=1)
                db.add(prog)
            else:
                prog.crowns = max(prog.crowns, 1)
            from datetime import datetime, timezone

            prog.completed_at = datetime.now(timezone.utc)
            lesson_completed = True

    db.commit()
    db.refresh(st)

    return SubmitResult(
        correct=result.correct,
        score=result.score,
        feedback=result.feedback,
        xp_gained=xp_gain,
        lesson_completed=lesson_completed,
        total_xp=st.total_xp,
        current_streak=st.current_streak,
    )


@router.get("/stats", response_model=StatsOut)
def get_stats(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> StatsOut:
    from app.models import UserStats

    st = db.get(UserStats, user.id)
    if not st:
        return StatsOut(total_xp=0, current_streak=0, longest_streak=0)
    return StatsOut(
        total_xp=st.total_xp,
        current_streak=st.current_streak,
        longest_streak=st.longest_streak,
    )
