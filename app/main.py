import uuid
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.core.config import settings
from app.core.database import engine
from app.core.exceptions import AppException
from app.core.logging import get_logger, setup_logging, trace_id_var
from app.modules.lines.router import router as lines_router
from app.modules.products.router import router as products_router
from app.modules.batch_sizes.router import router as batch_sizes_router
from app.modules.batch_sizes.router import product_router as batch_sizes_product_router
from app.modules.packaging.router import router as packaging_materials_router
from app.modules.packaging.router import product_router as packaging_materials_product_router

setup_logging()
logger = get_logger(__name__)

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info(f"Starting up — env={settings.APP_ENV}")
    yield
    await engine.dispose()
    logger.info("Shutdown complete — engine disposed")


app = FastAPI(
    title="Production Resources API",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ── Промежуточное программное обеспечение: вставляйте trace_id на запрос ─────────────────────────────────
@app.middleware("http")
async def trace_id_middleware(request: Request, call_next):  # type: ignore[no-untyped-def]
    tid = request.headers.get("X-Trace-Id", str(uuid.uuid4()))
    token = trace_id_var.set(tid)
    response = await call_next(request)
    response.headers["X-Trace-Id"] = tid
    trace_id_var.reset(token)
    return response


# ── Глобальные обработчики исключений ────────────────────────────────────────────────
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    logger.warning(f"AppException: {exc.message} — path={request.url.path}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(ValidationError)
async def pydantic_validation_handler(request: Request, exc: ValidationError) -> JSONResponse:
    logger.warning(f"ValidationError — path={request.url.path}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(f"Unhandled exception — path={request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


# ── Health check ─────────────────────────────────────────────────────────────
@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok", "env": settings.APP_ENV}


# ── Routers ──────────────────────────────────────────────────────────────────
app.include_router(lines_router, prefix=API_PREFIX)
app.include_router(products_router, prefix=API_PREFIX)
app.include_router(batch_sizes_product_router, prefix=API_PREFIX)
app.include_router(batch_sizes_router, prefix=API_PREFIX)
app.include_router(packaging_materials_product_router, prefix=API_PREFIX)
app.include_router(packaging_materials_router, prefix=API_PREFIX)
