from typing import Any, Dict, List
from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

from app.core.config import settings
from app.services.query_service import execute_sql_query
from app.services.metrics_service import get_top_objects, get_performance_metrics


async def run_query(sql: str, connection_string: str = None, user_id=None, db_session: AsyncSession = None):
    cs = connection_string or settings.database_url
    return await execute_sql_query(sql, db_session, connection_string=cs, user_id=user_id)


async def get_schema(connection_string: str = None) -> List[Dict[str, Any]]:
    cs = connection_string or settings.database_url
    engine = create_async_engine(cs, future=True, echo=False)
    async with engine.begin() as conn:
        insp = inspect(conn.sync_engine)
        tables = []
        for table_name in insp.get_table_names():
            columns = insp.get_columns(table_name)
            tables.append({"table": table_name, "columns": columns})
    await engine.dispose()
    return tables


async def get_top_objects_tool(db: AsyncSession):
    return await get_top_objects(db)


async def get_performance_metrics_tool(db: AsyncSession, from_date=None, to_date=None):
    return await get_performance_metrics(db, from_date, to_date)


async def analyze_query(sql: str) -> Dict[str, Any]:
    # simple heuristic
    warnings = []
    if "*" in sql and "select" in sql.lower():
        warnings.append("Avoid SELECT * for performance")
    if "join" in sql.lower() and "on" not in sql.lower():
        warnings.append("Joins usually require ON condition")
    return {"sql": sql, "warnings": warnings}


async def detect_anomalies(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    values = [item.get("value", 0) for item in data]
    if not values:
        return {"anomalies": []}
    avg = sum(values) / len(values)
    threshold = avg * 2
    anomalies = [item for item in data if item.get("value", 0) > threshold]
    return {"anomalies": anomalies, "avg": avg, "threshold": threshold}


async def summarize_data(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {
        "count": len(data),
        "keys": list(data[0].keys()) if data else [],
        "sample": data[:5],
    }
