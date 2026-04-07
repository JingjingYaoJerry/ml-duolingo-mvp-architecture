"""Streak and XP using user's local calendar date (IANA timezone string)."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User, UserDailyXp, UserStats


def _today_local(user: User) -> date:
    try:
        tz = ZoneInfo(user.timezone)
    except Exception:
        tz = ZoneInfo("UTC")
    return datetime.now(tz).date()


def record_activity(db: Session, user: User, xp_gain: int) -> UserStats:
    st = db.execute(select(UserStats).where(UserStats.user_id == user.id)).scalar_one_or_none()
    if st is None:
        from app.auth_utils import ensure_user_stats

        st = ensure_user_stats(db, user)
        db.flush()

    today = _today_local(user)
    today_s = today.isoformat()
    last = st.last_activity_local_date

    if last is None:
        st.current_streak = 1
    elif last == today_s:
        pass
    else:
        try:
            last_d = date.fromisoformat(last)
        except ValueError:
            st.current_streak = 1
        else:
            if today - last_d == timedelta(days=1):
                st.current_streak += 1
            else:
                st.current_streak = 1

    st.last_activity_local_date = today_s
    if st.current_streak > st.longest_streak:
        st.longest_streak = st.current_streak

    st.total_xp += xp_gain

    row = db.execute(
        select(UserDailyXp).where(UserDailyXp.user_id == user.id, UserDailyXp.local_date == today)
    ).scalar_one_or_none()
    if row is None:
        row = UserDailyXp(user_id=user.id, local_date=today, xp=0)
        db.add(row)
    row.xp += xp_gain

    db.flush()
    return st
