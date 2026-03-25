from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(150), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(500), nullable=False)
    role = Column(String(50), default="user")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ConnectionConfig(Base):
    __tablename__ = "connection_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False)
    db_type = Column(String(50), default="sqlite")
    connection_string = Column(Text, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class QueryLog(Base):
    __tablename__ = "query_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    query = Column(Text, nullable=False)
    status = Column(String(50), default="success")
    execution_time_ms = Column(Integer, nullable=False)
    result_row_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class ObjectUsage(Base):
    __tablename__ = "object_usage"

    id = Column(Integer, primary_key=True, index=True)
    object_name = Column(String(200), nullable=False)
    object_type = Column(String(100), nullable=False)
    access_count = Column(Integer, default=0)
    last_accessed_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PerformanceMetric(Base):
    __tablename__ = "performance_metrics"

    id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("query_logs.id"), nullable=True)
    execution_time_ms = Column(Integer, nullable=False)
    cpu_usage_percent = Column(Integer, nullable=False)
    ram_usage_percent = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
