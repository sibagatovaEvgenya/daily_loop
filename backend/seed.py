"""Наполнение БД тестовыми данными через Faker.

Запуск из корня проекта:
    uv run python -m backend.seed

Скрипт идемпотентен: повторный запуск не создаёт дубликатов
(проверка по login / slug / title / уникальным парам).
"""
from __future__ import annotations

import random
from datetime import date, timedelta

from faker import Faker
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend.models import (
    Habit,
    HabitDailyMark,
    HabitWeeklyMark,
    News,
    NewsReaction,
    Topic,
    User,
)
from backend.services.security import hash_password

fake = Faker("ru_RU")
Faker.seed(42)
random.seed(42)

# ---- настройки объёма ----
N_USERS = 5
N_NEWS_PER_TOPIC = 6
N_HABITS_PER_USER = 4          # 2 daily + 2 weekly
DAYS_BACK = 21                 # сколько дней истории отметок генерировать
WEEKS_BACK = 6                 # сколько недель истории weekly-отметок

# фиксированный демо-аккаунт (чтобы было под чем зайти)
DEMO_LOGIN = "admin"
DEMO_PASSWORD = "admin123"

TOPICS = [
    ("politics", "Политика"),
    ("showbiz", "Звёзды шоу"),
    ("humor", "Юмор"),
    ("tech", "Технологии"),
]


# ---------------------------------------------------------------- helpers
def _monday(d: date) -> date:
    return d - timedelta(days=d.weekday())


def _ensure_topics(db: Session) -> dict[str, Topic]:
    result: dict[str, Topic] = {}
    for slug, name in TOPICS:
        topic = db.query(Topic).filter_by(slug=slug).one_or_none()
        if not topic:
            topic = Topic(slug=slug, name=name)
            db.add(topic)
            db.flush()
        result[slug] = topic
    db.commit()
    return result


def _ensure_users(db: Session) -> list[User]:
    users: list[User] = []

    admin = db.query(User).filter_by(login=DEMO_LOGIN).one_or_none()
    if not admin:
        admin = User(
            login=DEMO_LOGIN,
            password_hash=hash_password(DEMO_PASSWORD),
            display_name="Админ",
        )
        db.add(admin)
        db.flush()
    users.append(admin)

    for _ in range(N_USERS - 1):
        login = fake.unique.email()
        if db.query(User).filter_by(login=login).first():
            continue
        user = User(
            login=login,
            password_hash=hash_password("password123"),
            display_name=fake.name(),
        )
        db.add(user)
        db.flush()
        users.append(user)

    db.commit()
    return users


def _seed_news(db: Session, topics: dict[str, Topic]) -> None:
    for slug, topic in topics.items():
        existing = db.query(News).filter_by(topic_id=topic.id).count()
        need = max(0, N_NEWS_PER_TOPIC - existing)
        for _ in range(need):
            # дата создания — случайная в последние 30 дней
            created = fake.date_time_between(start_date="-30d", end_date="now")
            db.add(
                News(
                    topic_id=topic.id,
                    title=fake.sentence(nb_words=8).rstrip("."),
                    image_url=None,
                    content=fake.paragraph(nb_sentences=5),
                    created_at=created,
                    likes_count=0,
                    dislikes_count=0,
                    is_published=True,
                )
            )
    db.commit()


def _seed_reactions(db: Session, users: list[User]) -> None:
    news_all = db.query(News).all()
    for user in users:
        # каждый пользователь реагирует на ~60% новостей
        for news in random.sample(news_all, k=max(1, int(len(news_all) * 0.6))):
            exists = (
                db.query(NewsReaction)
                .filter_by(news_id=news.id, user_id=user.id)
                .first()
            )
            if exists:
                continue
            reaction = random.choice([1, 1, 1, -1])  # лайков больше
            db.add(
                NewsReaction(
                    news_id=news.id,
                    user_id=user.id,
                    reaction=reaction,
                )
            )
            if reaction == 1:
                news.likes_count += 1
            else:
                news.dislikes_count += 1
    db.commit()


def _seed_habits(db: Session, user: User) -> None:
    if db.query(Habit).filter_by(user_id=user.id).first():
        return

    today = date.today()
    daily_names = ["Зарядка", "Чтение 30 мин", "Вода 2 л", "Медитация", "Дневник"]
    weekly_names = ["Спортзал", "Прогулка 10к шагов", "Бассейн", "Поход в кино"]

    random.shuffle(daily_names)
    random.shuffle(weekly_names)

    daily_habits: list[Habit] = []
    weekly_habits: list[Habit] = []

    for i in range(N_HABITS_PER_USER // 2):
        h = Habit(
            user_id=user.id,
            name=daily_names[i],
            type="daily",
            goal_days=random.choice([21, 30, 60]),
            start_date=today - timedelta(days=DAYS_BACK),
            is_active=True,
        )
        db.add(h)
        daily_habits.append(h)

    for i in range(N_HABITS_PER_USER // 2):
        h = Habit(
            user_id=user.id,
            name=weekly_names[i],
            type="weekly",
            goal_days=None,
            start_date=today - timedelta(weeks=WEEKS_BACK),
            is_active=True,
        )
        db.add(h)
        weekly_habits.append(h)

    db.flush()

    # ---- отметки daily ----
    for habit in daily_habits:
        # вероятность выполнения зависит от привычки (0.4..0.9)
        p_done = random.uniform(0.4, 0.9)
        for d_offset in range(DAYS_BACK + 1):
            d = today - timedelta(days=d_offset)
            if d < habit.start_date:
                continue
            is_done = random.random() < p_done
            db.add(
                HabitDailyMark(
                    habit_id=habit.id,
                    mark_date=d,
                    is_done=is_done,
                )
            )

    # ---- отметки weekly ----
    this_monday = _monday(today)
    for habit in weekly_habits:
        p_done = random.uniform(0.3, 0.85)
        for w_offset in range(WEEKS_BACK + 1):
            week_start = this_monday - timedelta(weeks=w_offset)
            if week_start < _monday(habit.start_date):
                continue
            is_done = random.random() < p_done
            db.add(
                HabitWeeklyMark(
                    habit_id=habit.id,
                    week_start=week_start,
                    is_done=is_done,
                )
            )

    db.commit()


# ---------------------------------------------------------------- main
def run() -> None:
    db = SessionLocal()
    try:
        topics = _ensure_topics(db)
        users = _ensure_users(db)
        _seed_news(db, topics)
        _seed_reactions(db, users)
        for user in users:
            _seed_habits(db, user)

        print("Seed OK.")
        print(f"  users:          {db.query(User).count()}")
        print(f"  topics:         {db.query(Topic).count()}")
        print(f"  news:           {db.query(News).count()}")
        print(f"  reactions:      {db.query(NewsReaction).count()}")
        print(f"  habits:         {db.query(Habit).count()}")
        print(f"  daily marks:    {db.query(HabitDailyMark).count()}")
        print(f"  weekly marks:   {db.query(HabitWeeklyMark).count()}")
        print()
        print(f"Демо-вход: {DEMO_LOGIN} / {DEMO_PASSWORD}")
        print("Остальные пользователи: пароль password123")
        print("Их логины — сгенерированные email'ы (см. таблицу users).")
    finally:
        db.close()


if __name__ == "__main__":
    run()