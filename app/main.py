from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, connections, queries, reports, metrics, mcp
from app.db import init_db

app = FastAPI(title="DB Analytics + Query Platform", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    await init_db()

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(connections.router, prefix="/api/connections", tags=["connections"])
app.include_router(queries.router, prefix="/api/queries", tags=["queries"])
app.include_router(reports.router, prefix="/api/reports", tags=["reports"])
app.include_router(metrics.router, prefix="/api/metrics", tags=["metrics"])
app.include_router(mcp.router, prefix="/api/mcp", tags=["mcp"])

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}
