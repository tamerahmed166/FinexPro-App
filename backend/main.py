"""
FinexPro — نقطة الدخول الوحيدة للخادم.
"""

from contextlib import asynccontextmanager
import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from api.v1.api import api_router
from core.config import settings, validate_runtime_settings
from database.db import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("finexpro.app")

CORS_ALLOWED_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
CORS_ALLOWED_HEADERS = ["Authorization", "Content-Type", "X-Requested-With", "X-Request-ID"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s...", settings.PROJECT_NAME)
    errors, warnings = validate_runtime_settings(settings)
    for w in warnings:
        logger.warning("[config-warning] %s", w)
    if errors:
        for err in errors:
            logger.error("[config-error] %s", err)
        raise RuntimeError("Invalid runtime configuration. Fix environment variables before startup.")
    init_db()
    logger.info("Database ready")
    yield
    logger.info("Shutting down...")


app = FastAPI(title=settings.PROJECT_NAME, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=CORS_ALLOWED_METHODS,
    allow_headers=CORS_ALLOWED_HEADERS,
)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    started_at = time.perf_counter()
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    duration_ms = (time.perf_counter() - started_at) * 1000
    logger.info(
        'request_id=%s method=%s path="%s" status=%s duration_ms=%.2f',
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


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
