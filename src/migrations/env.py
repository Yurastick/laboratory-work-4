
import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

# Импортируем модели и Base проекта
from db import Base

# Конфигурация Alembic
config = context.config

# Получаем адрес PostgreSQL из переменной окружения
database_url = os.environ["DATABASE_URL"]

config.set_main_option(
    "sqlalchemy.url",
    database_url.replace("%", "%%")
)

# Настройка логирования
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Метаданные моделей SQLAlchemy
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Запуск миграций без подключения к базе данных."""

    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Запуск миграций с подключением к базе данных."""

    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()

    connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
