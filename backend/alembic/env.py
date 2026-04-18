from __future__ import annotations

import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool

from database.engine_factory import create_db_engine

# مسار backend على sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = None


def get_url() -> str:
    url = (os.getenv("ALEMBIC_DATABASE_URL") or "").strip()
    if url:
        return url
    from pathlib import Path

    from core.config import settings

    u = (getattr(settings, "REGISTRY_DATABASE_URL", None) or "").strip()
    if u:
        return u
    root = Path(__file__).resolve().parent.parent
    return f"sqlite:///{(root / 'registry.db').as_posix()}"


def run_migrations_offline() -> None:
    url = get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = create_db_engine(get_url(), poolclass=pool.NullPool)

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
