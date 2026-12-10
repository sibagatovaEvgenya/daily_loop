from datetime import date
from pydantic import BaseModel


class DailyMarkIn(BaseModel):
    habit_id: int
    mark_date: date
    is_done: bool


class WeeklyMarkIn(BaseModel):
    habit_id: int
    week_start: date
    is_done: bool


class MarkOut(BaseModel):
    habit_id: int
    date: date
    is_done: bool