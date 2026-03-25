from datetime import datetime
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.dependencies import get_db, get_current_user
from app.services.metrics_service import get_performance_metrics, get_top_objects, get_query_frequency

router = APIRouter()

@router.get("/performance")
async def performance_metrics(from_date: datetime = Query(None), to_date: datetime = Query(None), db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    data = await get_performance_metrics(db, from_date, to_date)
    return {"performance_metrics": [d.__dict__ for d in data]}


@router.get("/top-objects")
async def top_objects(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    data = await get_top_objects(db)
    return {"top_objects": [d.__dict__ for d in data]}


@router.get("/frequency")
async def query_frequency(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    data = await get_query_frequency(db)
    return {"query_frequency": data}
