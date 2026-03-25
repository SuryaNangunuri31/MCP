from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select

from app.models.models import ConnectionConfig


async def test_connection_string(connection_string: str) -> bool:
    try:
        engine = create_async_engine(connection_string, echo=False, future=True)
        async with engine.connect() as conn:
            await conn.execute(select(1))
        await engine.dispose()
        return True
    except Exception:
        return False


async def create_connection_config(db: AsyncSession, name: str, db_type: str, connection_string: str, created_by: int):
    entry = ConnectionConfig(name=name, db_type=db_type, connection_string=connection_string, created_by=created_by)
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return entry


async def list_connection_configs(db: AsyncSession):
    result = await db.execute(select(ConnectionConfig))
    return result.scalars().all()


async def get_connection_config(db: AsyncSession, connection_id: int):
    result = await db.execute(select(ConnectionConfig).filter(ConnectionConfig.id == connection_id))
    return result.scalars().first()
