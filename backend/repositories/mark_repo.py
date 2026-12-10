from datetime import date

from sqlalchemy import select

from backend.models.habit_daily_mark import HabitDailyMark
from backend.models.habit_weekly_mark import HabitWeeklyMark
from backend.repositories.base import BaseRepository


class MarkRepository(BaseRepository):
    def list_daily(self, habit_ids: list[int], date_from: date, date_to: date) -> list[HabitDailyMark]:
        stmt = select(HabitDailyMark).where(
            HabitDailyMark.habit_id.in_(habit_ids),
            HabitDailyMark.mark_date >= date_from,
            HabitDailyMark.mark_date <= date_to,
        )
        return list(self.db.execute(stmt).scalars())

    def list_weekly(self, habit_ids: list[int], week_from: date, week_to: date) -> list[HabitWeeklyMark]:
        stmt = select(HabitWeeklyMark).where(
            HabitWeeklyMark.habit_id.in_(habit_ids),
            HabitWeeklyMark.week_start >= week_from,
            HabitWeeklyMark.week_start <= week_to,
        )
        return list(self.db.execute(stmt).scalars())

    def upsert_daily(self, habit_id: int, mark_date: date, is_done: bool) -> HabitDailyMark:
        stmt = select(HabitDailyMark).where(
            HabitDailyMark.habit_id == habit_id, HabitDailyMark.mark_date == mark_date
        )
        row = self.db.execute(stmt).scalar_one_or_none()
        if row is None:
            row = HabitDailyMark(habit_id=habit_id, mark_date=mark_date, is_done=is_done)
            self.db.add(row)
        else:
            row.is_done = is_done
        self.db.commit()
        self.db.refresh(row)
        return row

    def upsert_weekly(self, habit_id: int, week_start: date, is_done: bool) -> HabitWeeklyMark:
        stmt = select(HabitWeeklyMark).where(
            HabitWeeklyMark.habit_id == habit_id, HabitWeeklyMark.week_start == week_start
        )
        row = self.db.execute(stmt).scalar_one_or_none()
        if row is None:
            row = HabitWeeklyMark(habit_id=habit_id, week_start=week_start, is_done=is_done)
            self.db.add(row)
        else:
            row.is_done = is_done
        self.db.commit()
        self.db.refresh(row)
        return row