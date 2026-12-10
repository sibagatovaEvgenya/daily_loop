# Daily Loop

Трекер привычек с календарём и лентой новостей. Тёмный минималистичный интерфейс, JWT-авторизация, ежедневные и еженедельные привычки, статистика и графики.

## Стек

| Слой | Технологии |
|---|---|
| Backend | Python 3.12+, FastAPI, SQLAlchemy 2.x (Mapped), Pydantic v2, Uvicorn |
| БД | PostgreSQL 14+ |
| Frontend | Vue 3 (Composition API, `<script setup>`), Vite |
| Аутентификация | JWT (Bearer), хеширование паролей |
| Наполнение БД | Faker (`backend/seed.py`) |

<img width="1855" height="849" alt="screen_app" src="https://github.com/user-attachments/assets/629deeec-aaed-4d23-b3a7-12e3f52a8bf1" />


## Возможности

- **Календарь** — просмотр дней, событий, привязка к привычкам.
- **Новости** — лента с темами и реакциями.
- **Трекер привычек**:
  - ежедневные привычки — чекбоксы по дням (последние 14 дней), прогресс к цели;
  - еженедельные привычки — отметки по неделям;
  - добавление и удаление привычек прямо из таблицы;
  - блок «Топ привычек»: лучшие (100%) и 2 худшие;
  - график выполнения по дням.

## Структура проекта

```
app_daily_loop/
├── backend/
│   ├── endpoints/          # роутеры FastAPI (habits, stats, auth, news, calendar)
│   ├── models/             # SQLAlchemy-модели (Habit, HabitDailyMark, HabitWeeklyMark, User, ...)
│   ├── repositories/       # доступ к БД (HabitRepository, MarkRepository, ...)
│   ├── services/           # бизнес-логика (HabitService, StatsService)
│   ├── schemas/            # Pydantic-схемы (HabitCreate, HabitOut, MarkOut, ...)
│   ├── database.py         # engine, SessionLocal, Base
│   ├── dependencies.py     # get_db, get_current_user
│   ├── seed.py             # наполнение БД через Faker
│   └── main.py             # точка входа FastAPI
├── frontend/
│   ├── src/
│   │   ├── components/     # DailyHabitsTable, WeeklyHabits, ChartBars, ...
│   │   ├── js/api.js       # обёртка над fetch + JWT
│   │   ├── css/            # variables.css, components.css, habits.css
│   │   └── ...
│   └── vite.config.js
├── .gitignore
├── requirements.txt
├── .env.example
└── README.md
```

## Быстрый старт

### 1. Требования

- Python 3.12+
- PostgreSQL 14+
- Node.js 18+ и npm

### 2. Клонирование и окружение

```bash
git clone <repo-url> app_daily_loop
cd app_daily_loop

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Установка uv

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Linux / macOS:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Проверка:

```bash
uv --version
```

### 4. Настройка зеркала пакетов (для России)

Создайте или откройте `pyproject.toml` и добавьте индекс:

```toml
[[tool.uv.index]]
name = "mirror"
url = "https://pypi.tuna.tsinghua.edu.cn/simple"
default = true
```

Либо задайте переменную окружения:

```bash
# Windows (PowerShell)
$env:UV_INDEX_URL = "https://pypi.tuna.tsinghua.edu.cn/simple"

# Linux / macOS
export UV_INDEX_URL="https://pypi.tuna.tsinghua.edu.cn/simple"
```

### 5. Установка зависимостей

```bash
uv sync
```

### 6. База данных

Создайте БД и пользователя:

```sql
CREATE USER daily_loop WITH PASSWORD 'daily_loop';
CREATE DATABASE daily_loop OWNER daily_loop;
```

Строка подключения (пример для `.env`):

```
DATABASE_URL=postgresql+psycopg://daily_loop:daily_loop@localhost:5432/daily_loop
```

Если используете `asyncpg` или другой драйвер — поправьте схему (`postgresql+asyncpg://...`). Убедитесь, что драйвер есть в зависимостях.

### 7. Миграции

Из папки `backend`:

```bash
cd backend
uv run alembic upgrade head
```

### 8. Запуск бэкенда

Из корня проекта:

```bash
uv run python run.py
```

- API: `http://localhost:8000/api`
- Swagger: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 9. Запуск фронтенда

```bash
cd frontend
npm install
npm run dev
```

Фронт поднимется на `http://localhost:5173` и проксирует `/api` на `http://localhost:8000` (см. `vite.config.js`). Если прокси не настроен — задайте `VITE_API_BASE_URL` или поправьте `BASE` в `src/js/api.js`.

## Наполнение БД тестовыми данными (`seed.py`)

`backend/seed.py` использует **Faker** для генерации реалистичных данных: пользователи, привычки, отметки за последние недели, новости.

### Запуск

Из папки `backend`:

```bash
cd backend
uv run python seed.py
```

Из корня проекта (если в `backend/` есть `__init__.py` и импорты вида `from backend.xxx`):

```bash
uv run python -m backend.seed
```

Выберите один способ, который работает у вас, и используйте его.

### Что создаётся

| Сущность | Количество | Примечание |
|---|---|---|
| Пользователи | несколько | логин/пароль — смотрите вывод скрипта |
| Ежедневные привычки | N | `type='daily'`, с `goal_days` |
| Еженедельные привычки | N | `type='weekly'` |
| Отметки `habit_daily_marks` | за последние ~30 дней | часть `is_done=true` |
| Отметки `habit_weekly_marks` | за последние ~8 недель | |
| Новости / темы | N | для ленты новостей |

Скрипт может быть неидемпотентным. Если он не делает `DELETE`/`TRUNCATE` перед вставкой — запускайте на чистой БД или добавьте очистку в начало:

```python
from backend.database import Base, engine
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)
```

### Учётные данные после seed

Скрипт выводит в консоль логины/пароли созданных пользователей. Если вывод не предусмотрен — загляните в `seed.py`, там должно быть что-то вроде:

```python
print(f"user: {user.login} / password: {password}")
```

Используйте их для входа через `/login` на фронте.

## Переменные окружения

| Переменная | Назначение | Пример |
|---|---|---|
| `DATABASE_URL` | строка подключения к PostgreSQL | `postgresql+psycopg://user:pass@localhost:5432/daily_loop` |
| `SECRET_KEY` | секрет для подписи JWT | `change-me-in-production` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | время жизни токена | `1440` |

Создайте `.env` в корне `backend/` (или в корне проекта — зависит от того, как читаете настройки) и не коммитьте его. Добавьте `.env` в `.gitignore`. Образец — `.env.example`.

## Основные эндпоинты

| Метод | Путь | Описание |
|---|---|---|
| `POST` | `/api/auth/login` | вход, возвращает JWT |
| `GET` | `/api/auth/me` | текущий пользователь |
| `GET` | `/api/habits` | список привычек пользователя |
| `POST` | `/api/habits` | создать привычку (`name`, `type`, `goal_days`, `start_date`) |
| `PATCH` | `/api/habits/{id}` | обновить привычку |
| `DELETE` | `/api/habits/{id}` | удалить привычку (каскадно удаляет отметки) |
| `POST` | `/api/habits/daily/mark` | поставить/снять отметку за день |
| `POST` | `/api/habits/weekly/mark` | поставить/снять отметку за неделю |
| `GET` | `/api/stats?date_from=...&date_to=...` | статистика: `daily_by_day`, `marks`, `top`, `attention`, `weekly` |
| `GET` | `/api/topics`, `/api/news` | новости и темы |
| `POST` | `/api/reactions/{news_id}` | реакция на новость |

Полная документация — в Swagger (`/docs`).

## Схема данных (ключевое)

```
users
  └── habits (type: daily | weekly, goal_days, start_date, is_active)
        ├── habit_daily_marks  (habit_id, mark_date, is_done)   UNIQUE(habit_id, mark_date)
        └── habit_weekly_marks (habit_id, week_start, is_done)  UNIQUE(habit_id, week_start)
```

`habit_daily_marks.habit_id` и `habit_weekly_marks.habit_id` — `FOREIGN KEY ... ON DELETE CASCADE`, поэтому удаление привычки автоматически чистит отметки.

`mark_date` — конкретный день; `week_start` — понедельник недели.

## Разработка

### Полезные команды

```bash
# бэкенд (из корня проекта)
uv run python run.py
uv run alembic -c backend/alembic.ini upgrade head
uv run python -m backend.seed

# фронтенд (из frontend/)
npm run dev
npm run build
npm run preview

# линтеры (если настроены)
uv run ruff check backend
npm run lint
```

### Соглашения

- Backend: слои `endpoints → services → repositories → models`. Эндпоинты не ходят в БД напрямую — только через репозитории/сервисы.
- Frontend: компоненты — «тупые» (presentational), работа с API — в родителе (`HabitsScreen.vue`), обёртка — `src/js/api.js`.
- Стили: CSS-переменные в `variables.css`, общие классы в `components.css`, специфика — в `habits.css`.

## Частые проблемы

| Симптом | Причина | Решение |
|---|---|---|
| `500` на `/api/stats` | несовпадение сигнатуры `_build_weekly` | вызывайте `self._build_weekly(habits, weekly_rows, date_from, date_to)` |
| Привычка добавилась, но не видна | `weekly` строится только из отметок | `_build_weekly` должен генерировать недели от `date_from` до `date_to`, а не из `weekly_rows` |
| `401` на всех запросах | истёк JWT | перелогиниться; `api.js` сам редиректит на `/login` |
| `422` при `POST /habits` | `goal_days` пришёл строкой `""` | отправляйте `null` или число |
| Пустая таблица после `seed.py` | скрипт пишет в другую БД | проверьте `DATABASE_URL` в окружении, под которым запускаете seed |
| CORS-ошибка | фронт и бэк на разных портах без прокси | настройте `CORSMiddleware` в `main.py` или прокси в `vite.config.js` |
| Медленная установка пакетов | нет доступа к pypi.org из РФ | настройте зеркало (см. шаг 4) |
| `run.py` не найден | запуск не из корня | выполните `uv run python run.py` из корня `app_daily_loop/` |
