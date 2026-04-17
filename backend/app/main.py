from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import findings, reports, scans, session_credentials, targets
from app.core.config import settings
from app.db.session import Base, engine


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Authorized Web Security Scanner",
    version="0.1.0",
    description="仅用于已授权 Web 资产的安全扫描与修复建议输出。",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(targets.router, prefix="/api")
app.include_router(session_credentials.router, prefix="/api")
app.include_router(scans.router, prefix="/api")
app.include_router(findings.router, prefix="/api")
app.include_router(reports.router, prefix="/api")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
