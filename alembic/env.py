from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool
import sys
import os
from alembic import context
from dotenv import load_dotenv

# ============================================
# 1. ЗАГРУЗКА ПЕРЕМЕННЫХ ИЗ .env
# ============================================

# Находим путь к .env (на уровень выше)
dotenv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(dotenv_path)

# Формируем URL для базы данных из переменных окружения
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'password')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = os.getenv('DB_NAME', 'printer_service_db')

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ============================================
# 2. ПУТИ ДЛЯ ИМПОРТОВ
# ============================================

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# ============================================
# 3. ИМПОРТ BASE И МОДЕЛЕЙ
# ============================================

from backend.database import Base
from backend.models import *

# ============================================

config = context.config
fileConfig(config.config_file_name)

# УСТАНАВЛИВАЕМ URL ИЗ ПЕРЕМЕННЫХ
config.set_main_option('sqlalchemy.url', DATABASE_URL)

target_metadata = Base.metadata

# ============================================

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
