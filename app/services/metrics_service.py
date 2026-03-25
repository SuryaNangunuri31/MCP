from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import PerformanceMetric, ObjectUsage


async def get_performance_metrics(db: AsyncSession, from_date: datetime = None, to_date: datetime = None):
    stmt = select(PerformanceMetric)
    if from_date:
        stmt = stmt.filter(PerformanceMetric.created_at >= from_date)
    if to_date:
        stmt = stmt.filter(PerformanceMetric.created_at <= to_date)
    result = await db.execute(stmt.order_by(PerformanceMetric.created_at.desc()))
    return result.scalars().all()


async def get_top_objects(db: AsyncSession, top_n: int = 10):
    stmt = select(ObjectUsage).order_by(ObjectUsage.access_count.desc()).limit(top_n)
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_query_frequency(db: AsyncSession):
    # approximate frequency by query count per hour
    q = select(func.strftime("%Y-%m-%d %H:00", PerformanceMetric.created_at).label("bucket"), func.count().label("count")).group_by("bucket").order_by("bucket")
    result = await db.execute(q)
    return [{"bucket": row[0], "count": row[1]} for row in result.fetchall()]
