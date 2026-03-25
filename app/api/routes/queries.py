from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.schemas import QueryExecuteRequest, QueryExecuteResponse
from app.services.dependencies import get_db, get_current_user
from app.services.query_service import execute_sql_query, validate_sql_query
from app.services.connection_service import get_connection_config
from app.core.config import settings

router = APIRouter()

@router.post("/execute", response_model=QueryExecuteResponse)
async def execute_query(payload: QueryExecuteRequest, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    try:
        validate_sql_query(payload.sql)

        connection_string = settings.database_url
        if payload.connection_id is not None:
            connection_config = await get_connection_config(db, payload.connection_id)
            if not connection_config:
                raise HTTPException(status_code=404, detail="Connection config not found")
            connection_string = connection_config.connection_string

        out = await execute_sql_query(payload.sql, db, connection_string=connection_string, user_id=current_user.id)
        return QueryExecuteResponse(**out)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate")
async def validate_query(payload: QueryExecuteRequest):
    try:
        validate_sql_query(payload.sql)
        return {"valid": True}
    except ValueError as e:
        return {"valid": False, "error": str(e)}
