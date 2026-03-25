from fastapi import APIRouter

from app.api.routes import auth, connections, queries, reports, metrics, mcp

__all__ = ["auth", "connections", "queries", "reports", "metrics", "mcp"]
