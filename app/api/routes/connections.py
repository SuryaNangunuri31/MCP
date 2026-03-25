from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.schemas import ConnectionConfigCreate, ConnectionConfigResponse
from app.services.connection_service import test_connection_string, create_connection_config, list_connection_configs
from app.services.dependencies import get_db, get_admin_user

router = APIRouter()

@router.post("/test")
async def test_connection(payload: ConnectionConfigCreate):
    ok = await test_connection_string(payload.connection_string)
    if not ok:
        raise HTTPException(status_code=400, detail="Connection test failed")
    return {"status": "ok", "message": "connection successful"}


@router.post("/", response_model=ConnectionConfigResponse)
async def save_connection(payload: ConnectionConfigCreate, current_user=Depends(get_admin_user), db: AsyncSession = Depends(get_db)):
    if not await test_connection_string(payload.connection_string):
        raise HTTPException(status_code=400, detail="Connection test failed")
    entry = await create_connection_config(db, payload.name, payload.db_type, payload.connection_string, current_user.id)
    return entry


@router.get("/", response_model=list[ConnectionConfigResponse])
async def get_connections(current_user=Depends(get_admin_user), db: AsyncSession = Depends(get_db)):
    entries = await list_connection_configs(db)
    return entries
