from datetime import date, timedelta

from backend.models.habit import Habit
from backend.models.habit_weekly_mark import HabitWeeklyMark
from backend.repositories.habit_repo import HabitRepository
from backend.repositories.mark_repo import MarkRepository


class StatsService:
    def __init__(self, habit_repo: HabitRepository, mark_repo: MarkRepository):
        self.habit_repo = habit_repo
        self.mark_repo = mark_repo

    def snapshot(self, user_id: int, date_from: date, date_to: date) -> dict:
        habits = self.habit_repo.list_by_user(user_id, only_active=True)
        habit_ids = [h.id for h in habits]

        daily_rows = self.mark_repo.list_daily(habit_ids, date_from, date_to) if habit_ids else []
        weekly_rows = self.mark_repo.list_weekly(habit_ids, date_from, date_to) if habit_ids else []

        # --- отметки в разрезе привычек (для чекбоксов) ---
        marks: dict[int, dict[str, bool]] = {}
        for row in daily_rows:
            marks.setdefault(row.habit_id, {})[row.mark_date.isoformat()] = row.is_done

        # --- агрегат по дням (для графика) ---
        daily_by_day: dict[str, dict] = {}
        for row in daily_rows:
            d = row.mark_date.isoformat()
            bucket = daily_by_day.setdefault(d, {"done": 0, "total": 0})
            bucket["total"] += 1
            if row.is_done:
                bucket["done"] += 1

        # --- прогресс по каждой ежедневной привычке ---
        progress: list[dict] = []
        for h in habits:
            if h.type != "daily":
                continue
            if not h.goal_days:
                percent = 0
            else:
                done = sum(1 for v in marks.get(h.id, {}).values() if v)
                percent = min(100, round(done / h.goal_days * 100))
            progress.append({
                "habit_id": h.id,
                "name": h.name,
                "percent": percent,
            })

        # Лучшие: только привычки с 100%
        top = [p for p in progress if p["percent"] >= 100]

        # Худшие: ровно 2 привычки с наименьшим процентом
        attention = sorted(progress, key=lambda p: (p["percent"], p["name"]))[:2]

        # --- еженедельные привычки ---
        weekly = self._build_weekly(habits, weekly_rows, date_from, date_to)

        return {
            "daily_by_day": daily_by_day,
            "marks": marks,
            "top": top,
            "attention": attention,
            "weekly": weekly,
        }

    def _build_weekly(
        self,
        habits: list[Habit],
        weekly_rows: list[HabitWeeklyMark],
        date_from: date,
        date_to: date,
    ) -> list[dict]:
        weekly_habits = [h for h in habits if h.type == "weekly"]
        if not weekly_habits:
            return []

        weekly_habits_by_id = {h.id: h for h in weekly_habits}

        # отметки: week_start -> {habit_id: is_done}
        by_week: dict[str, dict[int, bool]] = {}
        for row in weekly_rows:
            if row.habit_id not in weekly_habits_by_id:
                continue
            key = row.week_start.isoformat()
            by_week.setdefault(key, {})[row.habit_id] = row.is_done

        # Начало периода — понедельник недели, в которую попадает date_from
        first_monday = date_from - timedelta(days=date_from.weekday())
        # Конец — не позже date_to
        last_monday = date_to - timedelta(days=date_to.weekday())

        result: list[dict] = []
        current = first_monday
        while current <= last_monday:
            week_start_iso = current.isoformat()
            week_end = current + timedelta(days=6)

            done_map = by_week.get(week_start_iso, {})
            items: list[dict] = []
            done_count = 0
            for h in weekly_habits:
                is_done = bool(done_map.get(h.id, False))
                if is_done:
                    done_count += 1
                items.append({
                    "habit_id": h.id,
                    "name": h.name,
                    "is_done": is_done,
                })

            total = len(items)
            percent = round(done_count / total * 100) if total else 0

            result.append({
                "week_start": week_start_iso,
                "label": f"{current.strftime('%d.%m')} – {week_end.strftime('%d.%m')}",
                "done": done_count,
                "total": total,
                "percent": percent,
                "habits": items,
            })

            current += timedelta(days=7)

        return result