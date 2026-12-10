from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.dependencies import get_db, get_current_user
from backend.models.user import User
from backend.repositories.habit_repo import HabitRepository
from backend.repositories.mark_repo import MarkRepository
from backend.schemas.habit import HabitCreate, HabitOut, HabitUpdate
from backend.schemas.mark import DailyMarkIn, MarkOut, WeeklyMarkIn
from backend.services.habit_service import HabitService

router = APIRouter()


@router.get("", response_model=list[HabitOut])
def list_habits(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return HabitRepository(db).list_by_user(user.id)


@router.post("", response_model=HabitOut, status_code=201)
def create_habit(
    payload: HabitCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    service = HabitService(HabitRepository(db), MarkRepository(db))
    data = payload.model_dump(exclude_unset=True)
    if not data.get("start_date"):
        data["start_date"] = date.today()
    return service.create(user.id, data)


@router.patch("/{habit_id}", response_model=HabitOut)
def update_habit(
    habit_id: int,
    payload: HabitUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    repo = HabitRepository(db)
    habit = repo.get(habit_id, user.id)
    if not habit:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Habit not found")
    data = payload.model_dump(exclude_unset=True)
    if not data:
        return habit
    return repo.update(habit, data)


@router.delete("/{habit_id}", status_code=204)
def delete_habit(
    habit_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    repo = HabitRepository(db)
    habit = repo.get(habit_id, user.id)
    if not habit:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Habit not found")
    repo.delete(habit)


@router.post("/daily/mark", response_model=MarkOut)
def mark_daily(
    payload: DailyMarkIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    service = HabitService(HabitRepository(db), MarkRepository(db))
    row = service.toggle_daily(payload.habit_id, user.id, payload.mark_date, payload.is_done)
    return MarkOut(habit_id=row.habit_id, date=row.mark_date, is_done=row.is_done)


@router.post("/weekly/mark", response_model=MarkOut)
def mark_weekly(
    payload: WeeklyMarkIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    service = HabitService(HabitRepository(db), MarkRepository(db))
    row = service.toggle_weekly(payload.habit_id, user.id, payload.week_start, payload.is_done)
    return MarkOut(habit_id=row.habit_id, date=row.week_start, is_done=row.is_done)