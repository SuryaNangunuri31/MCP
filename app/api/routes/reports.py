from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.dependencies import get_db, get_current_user
from app.services.report_service import total_users_count, user_access_logs, total_objects_by_type

router = APIRouter()

@router.get("/users/total")
async def get_total_users(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    count = await total_users_count(db)
    return {"total_users": count}


@router.get("/access-logs")
async def get_access_logs(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    logs = await user_access_logs(db)
    return {"logs": [l.__dict__ for l in logs]}


@router.get("/objects/summary")
async def get_objects_summary(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    summary = await total_objects_by_type(db)
    return {"object_summary": summary}
