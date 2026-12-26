"""Replace migrations/env.py with this file."""
import asyncio

from alembic import context
from sqlalchemy import Connection

from ch11.db import make_engine
from ch11.models import Base


def migrate(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        render_as_batch=True,  # needed for ALTER TABLE on SQLite
    )
    with context.begin_transaction():
        context.run_migrations()


async def main() -> None:
    engine = make_engine()
    async with engine.connect() as connection:
        await connection.run_sync(migrate)
    await engine.dispose()


asyncio.run(main())
