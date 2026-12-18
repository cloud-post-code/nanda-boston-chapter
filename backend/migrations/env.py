"""Alembic environment: the database URL and schema come from the application."""

from alembic import context
from sqlalchemy import create_engine

from config import get_settings
from domain import models  # noqa: F401  (registers tables)
from infra.db import Base

target_metadata = Base.metadata


def run_migrations() -> None:
    engine = create_engine(get_settings().sqlalchemy_url)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations()
