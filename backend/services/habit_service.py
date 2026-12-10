from datetime import date

from fastapi import HTTPException, status

from backend.repositories.habit_repo import HabitRepository
from backend.repositories.mark_repo import MarkRepository


class HabitService:
    def __init__(self, habit_repo: HabitRepository, mark_repo: MarkRepository):
        self.habit_repo = habit_repo
        self.mark_repo = mark_repo

    def create(self, user_id: int, payload: dict):
        habit_type = payload["type"]
        if habit_type == "daily" and payload.get("goal_days") is None:
            payload["goal_days"] = 30
        if habit_type == "weekly":
            payload["goal_days"] = None
        return self.habit_repo.create(user_id, payload)

    def toggle_daily(self, habit_id: int, user_id: int, mark_date: date, is_done: bool):
        habit = self.habit_repo.get(habit_id, user_id)
        if not habit or habit.type != "daily":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Daily habit not found")
        return self.mark_repo.upsert_daily(habit_id, mark_date, is_done)

    def toggle_weekly(self, habit_id: int, user_id: int, week_start: date, is_done: bool):
        habit = self.habit_repo.get(habit_id, user_id)
        if not habit or habit.type != "weekly":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Weekly habit not found")
        return self.mark_repo.upsert_weekly(habit_id, week_start, is_done)