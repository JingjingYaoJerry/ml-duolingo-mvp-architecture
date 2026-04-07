"""Simplified SM-2 style updates per skill."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import UserSrsItem


def update_srs_for_skills(
    db: Session,
    user_id: int,
    skill_ids: list[int],
    quality: int,
) -> None:
    """
    quality: 0-5 style (we map correct/incorrect to 4 or 1).
    """
    now = datetime.now(timezone.utc)
    for sid in skill_ids:
        item = db.execute(
            select(UserSrsItem).where(UserSrsItem.user_id == user_id, UserSrsItem.skill_id == sid)
        ).scalar_one_or_none()
        if item is None:
            item = UserSrsItem(
                user_id=user_id,
                skill_id=sid,
                ease_factor=2.5,
                interval_days=1,
                repetitions=0,
            )
            db.add(item)

        if quality >= 3:
            item.repetitions += 1
            if item.repetitions == 1:
                item.interval_days = 1
            elif item.repetitions == 2:
                item.interval_days = 6
            else:
                item.interval_days = max(1, round(item.interval_days * item.ease_factor))
            item.ease_factor = max(1.3, item.ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)))
        else:
            item.repetitions = 0
            item.interval_days = 1
            item.ease_factor = max(1.3, item.ease_factor - 0.2)

        item.last_reviewed_at = now
        item.next_review_at = now + timedelta(days=item.interval_days)
        db.flush()
