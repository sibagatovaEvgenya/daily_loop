from datetime import date, timedelta

import weekly
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.dependencies import get_db, get_current_user
from backend.models.user import User
from backend.repositories.habit_repo import HabitRepository
from backend.repositories.mark_repo import MarkRepository
from backend.services.stats_service import StatsService

router = APIRouter()


@router.get("")
def stats(
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    date_to = date_to or date.today()
    date_from = date_from or (date_to - timedelta(days=13))
    habit_repo = HabitRepository(db)
    mark_repo = MarkRepository(db)
    service = StatsService(habit_repo, mark_repo)

    payload = service.snapshot(user.id, date_from, date_to)

    # Дополняем ответ разбивкой по привычкам (для чекбоксов)
    habits = habit_repo.list_by_user(user.id, only_active=True)
    habit_ids = [h.id for h in habits]
    rows = mark_repo.list_daily(habit_ids, date_from, date_to) if habit_ids else []

    marks: dict[int, dict[str, bool]] = {}
    for row in rows:
        marks.setdefault(row.habit_id, {})[row.mark_date.isoformat()] = row.is_done

    payload["marks"] = marks
    return payload
