from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.dependencies import get_db, get_current_user
from app.mcp.service import (
    run_query,
    get_schema,
    get_top_objects_tool,
    get_performance_metrics_tool,
    analyze_query,
    detect_anomalies,
    summarize_data,
)
from app.schemas.schemas import QueryExecuteRequest

router = APIRouter()

@router.get("/ping")
async def ping():
    return {"message": "mcp route alive"}


@router.post("/run-query")
async def run_query_endpoint(payload: QueryExecuteRequest, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    return await run_query(payload.sql, db_session=db, user_id=current_user.id)


@router.get("/schema")
async def schema_endpoint(current_user=Depends(get_current_user)):
    return await get_schema()


@router.get("/top-objects")
async def top_objects_endpoint(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    return {"top_objects": [o.__dict__ for o in await get_top_objects_tool(db)]}


@router.get("/performance-metrics")
async def performance_metrics_endpoint(from_date: datetime = None, to_date: datetime = None, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    return {"performance": [p.__dict__ for p in await get_performance_metrics_tool(db, from_date, to_date)]}


@router.post("/analyze-query")
async def analyze_query_endpoint(payload: QueryExecuteRequest, current_user=Depends(get_current_user)):
    return await analyze_query(payload.sql)


@router.post("/detect-anomalies")
async def detect_anomalies_endpoint(data: Any, current_user=Depends(get_current_user)):
    if not isinstance(data, list):
        raise HTTPException(status_code=400, detail="Payload must be a list of objects with values")
    return await detect_anomalies(data)


@router.post("/summarize")
async def summarize_endpoint(data: Any, current_user=Depends(get_current_user)):
    if not isinstance(data, list):
        raise HTTPException(status_code=400, detail="Payload must be a list of objects")
    return await summarize_data(data)
