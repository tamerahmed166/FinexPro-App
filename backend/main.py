"""
FinexPro — نقطة الدخول الوحيدة للخادم.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.v1.api import api_router
from core.config import settings, validate_runtime_settings
from database.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"Starting {settings.PROJECT_NAME}...")
    errors, warnings = validate_runtime_settings(settings)
    for w in warnings:
        print(f"[config-warning] {w}")
    if errors:
        for err in errors:
            print(f"[config-error] {err}")
        raise RuntimeError("Invalid runtime configuration. Fix environment variables before startup.")
    init_db()
    print("✓ Database ready")
    yield
    print("Shutting down...")


app = FastAPI(title=settings.PROJECT_NAME, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.PROJECT_NAME}


@app.get("/")
def root():
    return {"message": f"Welcome to {settings.PROJECT_NAME}", "docs": "/docs", "api": "/api/v1"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
