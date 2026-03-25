from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import User, QueryLog, ObjectUsage


async def total_users_count(db: AsyncSession) -> int:
    result = await db.execute(select(func.count()).select_from(User))
    return result.scalar_one()


async def user_access_logs(db: AsyncSession, limit: int = 100):
    result = await db.execute(select(QueryLog).order_by(QueryLog.created_at.desc()).limit(limit))
    return result.scalars().all()


async def total_objects_by_type(db: AsyncSession):
    result = await db.execute(select(ObjectUsage.object_type, func.count(ObjectUsage.id)).group_by(ObjectUsage.object_type))
    return [{"object_type": row[0], "count": row[1]} for row in result.fetchall()]
