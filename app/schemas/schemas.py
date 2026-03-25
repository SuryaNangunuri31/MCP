from datetime import datetime
from typing import Optional, List, Any

from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None


class UserBase(BaseModel):
    username: str
    email: EmailStr


class UserCreate(UserBase):
    password: str
    role: Optional[str] = "user"


class UserResponse(UserBase):
    id: int
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ConnectionConfigCreate(BaseModel):
    name: str
    db_type: str = "sqlite"
    connection_string: str


class ConnectionConfigResponse(ConnectionConfigCreate):
    id: int
    created_by: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


class QueryExecuteRequest(BaseModel):
    sql: str
    natural_language: Optional[str] = None
    connection_id: Optional[int] = None


class QueryExecuteResponse(BaseModel):
    columns: List[str]
    rows: List[List[Any]]
    row_count: int
    execution_time_ms: int


class ReportResponse(BaseModel):
    total_users: int
    total_objects: int
    object_breakdown: Any


class PerformanceMetricFilter(BaseModel):
    from_date: Optional[datetime]
    to_date: Optional[datetime]


class PlotDataPoint(BaseModel):
    timestamp: datetime
    value: float


class TopObjectResponse(BaseModel):
    object_name: str
    object_type: str
    access_count: int
