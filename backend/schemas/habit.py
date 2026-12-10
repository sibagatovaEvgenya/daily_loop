from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class HabitCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    type: str
    goal_days: int | None = None
    start_date: date | None = None

    @field_validator("type")
    @classmethod
    def check_type(cls, v: str) -> str:
        if v not in ("daily", "weekly"):
            raise ValueError("type must be 'daily' or 'weekly'")
        return v


class HabitUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=150)
    is_active: bool | None = None
    goal_days: int | None = None


class HabitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    name: str
    type: str
    goal_days: int | None
    start_date: date
    is_active: bool
    created_at: datetime