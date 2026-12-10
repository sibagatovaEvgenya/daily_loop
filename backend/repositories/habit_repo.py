from sqlalchemy import select

from backend.models.habit import Habit
from backend.repositories.base import BaseRepository


class HabitRepository(BaseRepository):
    def list_by_user(self, user_id: int, only_active: bool = False) -> list[Habit]:
        stmt = select(Habit).where(Habit.user_id == user_id).order_by(Habit.type, Habit.id)
        if only_active:
            stmt = stmt.where(Habit.is_active.is_(True))
        return list(self.db.execute(stmt).scalars())

    def get(self, habit_id: int, user_id: int) -> Habit | None:
        stmt = select(Habit).where(Habit.id == habit_id, Habit.user_id == user_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def create(self, user_id: int, data: dict) -> Habit:
        habit = Habit(user_id=user_id, **data)
        self.db.add(habit)
        self.db.commit()
        self.db.refresh(habit)
        return habit

    def update(self, habit: Habit, data: dict) -> Habit:
        for k, v in data.items():
            setattr(habit, k, v)
        self.db.commit()
        self.db.refresh(habit)
        return habit

    def delete(self, habit: Habit) -> None:
        self.db.delete(habit)
        self.db.commit()