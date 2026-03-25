import re
import time
from typing import Any

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import text, select

from app.models.models import QueryLog, ObjectUsage, PerformanceMetric


FORBIDDEN_SQL_PATTERNS = [r"\bDROP\b", r"\bDELETE\b"]


def validate_sql_query(query: str):
    lowered = query.strip().lower()
    for pattern in FORBIDDEN_SQL_PATTERNS:
        if re.search(pattern, lowered):
            raise ValueError("Forbidden SQL operation detected")
    return True


async def execute_sql_query(query: str, db_session: AsyncSession, connection_string: str = "sqlite+aiosqlite:///./app.db", user_id=None):
    validate_sql_query(query)
    engine = create_async_engine(connection_string, future=True, echo=False)
    start = time.perf_counter()
    async with engine.connect() as conn:
        result = await conn.execute(text(query))
        rows = result.fetchall()
        columns = result.keys()
        row_count = len(rows)
        await conn.commit()
    elapsed_ms = int((time.perf_counter() - start) * 1000)
    await engine.dispose()

    # log query
    log = QueryLog(query=query, status="success", execution_time_ms=elapsed_ms, result_row_count=row_count, user_id=user_id)
    db_session.add(log)
    await db_session.commit()

    # update object usage (simple example parses FROM table)
    _update_object_usage(db_session, query)

    # store performance metrics
    metric = PerformanceMetric(query_id=log.id, execution_time_ms=elapsed_ms, cpu_usage_percent=5, ram_usage_percent=20)
    db_session.add(metric)
    await db_session.commit()

    return {
        "columns": list(columns),
        "rows": [list(r) for r in rows],
        "row_count": row_count,
        "execution_time_ms": elapsed_ms,
    }


def _extract_objects_from_query(query: str):
    matches = re.findall(r"\bFROM\s+([\w\.\"]+)|\bJOIN\s+([\w\.\"]+)", query, flags=re.IGNORECASE)
    objects = [item for pair in matches for item in pair if item]
    return objects


async def _update_object_usage(db_session: AsyncSession, query: str):
    objects = _extract_objects_from_query(query)
    for obj in objects:
        stmt = select(ObjectUsage).filter(ObjectUsage.object_name == obj)
        existing = (await db_session.execute(stmt)).scalars().first()
        if existing:
            existing.access_count += 1
        else:
            new_obj = ObjectUsage(object_name=obj, object_type="table", access_count=1)
            db_session.add(new_obj)
    await db_session.commit()
